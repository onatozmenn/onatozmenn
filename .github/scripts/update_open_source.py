"""Refresh the live numbers and repository names in README.md.

The README marks the values that should stay in sync with GitHub:

    <!-- merged:external -->420<!-- /merged -->
    <!-- projects:external -->17<!-- /projects -->
    <!-- merged:openhands -->19<!-- /merged -->
    <!-- merged:dreamshiftdev/dreamshift -->341<!-- /merged -->
    <!-- repo:dreamshiftdev/dreamshift -->...<!-- /repo -->
    <!-- repo-name:modelcontextprotocol/rust-sdk -->...<!-- /repo-name -->
    <!-- repo-list:org:OpenHands -->...<!-- /repo-list -->
    <!-- other-prs:start -->...<!-- other-prs:end -->

`merged:` markers can name a preset query, a repository slug (resolved through
the API so renames like taskdesk -> dreamshift follow automatically), or a raw
GitHub search query. `repo:` and `repo-name:` markers resolve a slug to its
current canonical name and URL. The `other-prs` block lists every remaining
external repository with merged PRs plus repositories with open PRs.
"""

from __future__ import annotations

import collections
import datetime as dt
import json
import os
import pathlib
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

API = "https://api.github.com"
AUTHOR = "onatozmenn"
README = pathlib.Path("README.md")

# Repositories excluded from the external contribution stats: this profile repo
# itself (covered by -user:) and the author's own projects.
EXCLUDED_REPOS = (
    "-repo:deed-lang/deed",
    "-repo:deed-lang/deed-lang.github.io",
    "-repo:atlas-depot/atlas",
)
EXTERNAL_BASE = " ".join(
    (
        f"author:{AUTHOR}",
        "type:pr",
        f"-user:{AUTHOR}",
        *EXCLUDED_REPOS,
    )
)

NAMED_QUERIES = {
    "external": f"{EXTERNAL_BASE} is:merged",
    "external-open": f"{EXTERNAL_BASE} is:open",
    "openhands": f"author:{AUTHOR} org:OpenHands type:pr is:merged",
}

# Curated projects that get their own bullets in the Open source section.
CURATED_ORG = "openhands"
CURATED_REPOS = (
    "dreamshiftdev/dreamshift",
    "docker/docker-agent",
    "modelcontextprotocol/rust-sdk",
    "canonical/multipass",
)

MARKER_RE = re.compile(
    r"<!-- (merged|projects|repo|repo-name|repo-list):(.*?) -->(.*?)<!-- /\1 -->",
    re.DOTALL,
)
OTHER_RE = re.compile(
    r"<!-- other-prs:start -->.*?<!-- other-prs:end -->", re.DOTALL
)

_token: str | None = None


def token() -> str | None:
    """Use GH_TOKEN/GITHUB_TOKEN in CI, or the local gh CLI login."""
    global _token
    if _token is not None:
        return _token or None
    for var in ("GH_TOKEN", "GITHUB_TOKEN"):
        value = os.environ.get(var)
        if value:
            _token = value
            return value
    try:
        result = subprocess.run(
            ["gh", "auth", "token"],
            check=True,
            capture_output=True,
            text=True,
        )
        _token = result.stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        _token = ""
    return _token or None


def api(url: str, *, body: dict | None = None) -> dict:
    """Call a GitHub API endpoint, waiting out primary/secondary rate limits."""
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "onatozmenn-profile-readme",
    }
    auth = token()
    if auth:
        headers["Authorization"] = f"Bearer {auth}"
    data = None
    if body is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(body).encode("utf-8")

    for attempt in range(5):
        request = urllib.request.Request(url, data=data, headers=headers)
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as error:
            detail = error.read().decode("utf-8", "replace")
            if error.code in (403, 429) and attempt < 4:
                retry_after = error.headers.get("Retry-After")
                reset = error.headers.get("X-RateLimit-Reset")
                if retry_after:
                    wait = float(retry_after) + 1
                elif reset and "rate limit" in detail.lower():
                    wait = max(1.0, int(reset) - time.time() + 2)
                else:
                    wait = 5.0 * (attempt + 1)
                time.sleep(min(wait, 70))
                continue
            raise RuntimeError(
                f"GitHub API {error.code} for {url}: {detail[:300]}"
            ) from error
    raise RuntimeError(f"GitHub API kept failing for {url}")


def graphql(query: str) -> dict:
    return api(f"{API}/graphql", body={"query": query})


def search_page(query: str, page: int = 1) -> dict:
    encoded = urllib.parse.quote_plus(query)
    url = (
        f"{API}/search/issues?q={encoded}&per_page=100&page={page}"
        "&sort=created&order=asc"
    )
    return api(url)


def fetch_all(query: str) -> list[dict]:
    """Return every search result, splitting by date if past GitHub's 1,000 cap."""
    first = search_page(query)
    total = first.get("total_count", 0)
    if total <= 1000:
        items = list(first.get("items", []))
        pages = min((total + 99) // 100, 10)
        for page in range(2, pages + 1):
            items.extend(search_page(query, page).get("items", []))
        return items

    start = dt.date(2025, 1, 1)
    end = dt.datetime.now(dt.timezone.utc).date()

    def collect(lo: dt.date, hi: dt.date) -> list[dict]:
        ranged = f"{query} created:{lo.isoformat()}..{hi.isoformat()}"
        first_page = search_page(ranged)
        count = first_page.get("total_count", 0)
        if count > 1000 and lo < hi:
            mid = lo + dt.timedelta(days=(hi - lo).days // 2)
            return collect(lo, mid) + collect(mid + dt.timedelta(days=1), hi)
        result = list(first_page.get("items", []))
        pages = min((count + 99) // 100, 10)
        for page in range(2, pages + 1):
            result.extend(search_page(ranged, page).get("items", []))
        return result

    return collect(start, end)


def repo_from_item(item: dict) -> str:
    return item["repository_url"].split("/repos/", 1)[1]


def is_slug(value: str) -> bool:
    return "/" in value and " " not in value and value.count("/") == 1


def resolve_repos(slugs: set[str]) -> dict[str, dict]:
    """Resolve repo slugs to their current canonical name, full name and URL."""
    resolved: dict[str, dict] = {}
    ordered = sorted(slugs, key=str.lower)
    for offset in range(0, len(ordered), 50):
        batch = ordered[offset : offset + 50]
        fields = []
        for index, slug in enumerate(batch):
            owner, name = slug.split("/", 1)
            fields.append(
                f"  r{index}: repository(owner: {json.dumps(owner)}, "
                f"name: {json.dumps(name)}) {{ name nameWithOwner url }}"
            )
        payload = graphql("query {\n" + "\n".join(fields) + "\n}")
        data = payload.get("data") or {}
        for index, slug in enumerate(batch):
            node = data.get(f"r{index}")
            if node:
                info = {
                    "name": node["name"],
                    "full_name": node["nameWithOwner"],
                    "url": node["url"],
                }
            else:
                name = slug.split("/", 1)[1]
                info = {
                    "name": name,
                    "full_name": slug,
                    "url": f"https://github.com/{slug}",
                }
            resolved[slug.lower()] = info
            resolved[info["full_name"].lower()] = info
    return resolved


def join_sentence(parts: list[str]) -> str:
    if not parts:
        return ""
    if len(parts) == 1:
        return parts[0]
    return ", ".join(parts[:-1]) + " and " + parts[-1]


def render_other_block(
    merged_counts: collections.Counter[str],
    open_counts: collections.Counter[str],
    curated_repos: set[str],
) -> str:
    other_parts = []
    for full_name, count in sorted(
        merged_counts.items(), key=lambda kv: (-kv[1], kv[0].lower())
    ):
        owner = full_name.split("/", 1)[0].lower()
        if owner == CURATED_ORG or full_name.lower() in curated_repos:
            continue
        other_parts.append(
            f"[{full_name}](https://github.com/{full_name}) ({count})"
        )

    open_parts = [
        f"[{full_name}](https://github.com/{full_name}) ({count})"
        for full_name, count in sorted(
            open_counts.items(), key=lambda kv: (-kv[1], kv[0].lower())
        )
    ]

    lines = ["<!-- other-prs:start -->"]
    if other_parts:
        lines.append(
            f"- Other merged PRs landed in {join_sentence(other_parts)}."
        )
    else:
        lines.append("- _No other merged pull requests yet._")
    if open_parts:
        lines.append(f"- I also have open PRs in {join_sentence(open_parts)}.")
    lines.append("<!-- other-prs:end -->")
    return "\n".join(lines)


def main() -> None:
    text = README.read_text(encoding="utf-8")
    matches = list(MARKER_RE.finditer(text))
    if not matches:
        sys.exit("README.md has no open-source markers to update")

    # Collect every repo slug we need the API to resolve first.
    slugs: set[str] = set(CURATED_REPOS)
    for match in matches:
        kind, raw_value = match.group(1), match.group(2).strip()
        if kind in ("repo", "repo-name") and is_slug(raw_value):
            slugs.add(raw_value)
        elif kind == "merged" and raw_value not in NAMED_QUERIES and is_slug(raw_value):
            slugs.add(raw_value)

    resolved = resolve_repos(slugs)
    curated_repos = {
        resolved.get(slug.lower(), {}).get("full_name", slug).lower()
        for slug in CURATED_REPOS
    }

    merged_query = NAMED_QUERIES["external"]
    open_query = NAMED_QUERIES["external-open"]
    merged_items = fetch_all(merged_query)
    open_items = fetch_all(open_query)

    merged_counts: collections.Counter[str] = collections.Counter()
    for item in merged_items:
        merged_counts[repo_from_item(item)] += 1
    open_counts: collections.Counter[str] = collections.Counter()
    for item in open_items:
        open_counts[repo_from_item(item)] += 1

    search_counts: dict[str, int] = {}

    def raw_count(query: str) -> int:
        if query not in search_counts:
            search_counts[query] = search_page(query).get("total_count", 0)
        return search_counts[query]

    def merged_value(value: str) -> str:
        if value == "external":
            return str(len(merged_items))
        if value == "openhands":
            return str(
                sum(
                    count
                    for repo, count in merged_counts.items()
                    if repo.split("/", 1)[0].lower() == CURATED_ORG
                )
            )
        if value in NAMED_QUERIES:
            return str(raw_count(NAMED_QUERIES[value]))
        if is_slug(value):
            info = resolved.get(value.lower())
            canonical = info["full_name"] if info else value
            return str(merged_counts.get(canonical, 0))
        return str(raw_count(value))

    def projects_value(value: str) -> str:
        if value == "external":
            return str(len(merged_counts))
        if value in NAMED_QUERIES:
            items = fetch_all(NAMED_QUERIES[value])
            return str(len({repo_from_item(item) for item in items}))
        items = fetch_all(value)
        return str(len({repo_from_item(item) for item in items}))

    def repo_link(value: str) -> str:
        info = resolved.get(value.lower())
        if info is None:
            name = value.split("/", 1)[-1]
            return f"[{name}](https://github.com/{value})"
        return f"[{info['name']}]({info['url']})"

    def repo_name(value: str) -> str:
        info = resolved.get(value.lower())
        if info is None:
            return value.split("/", 1)[-1]
        return info["name"]

    def repo_list(value: str) -> str:
        prefix = "org:"
        if not value.lower().startswith(prefix):
            return ""
        org = value[len(prefix) :].strip().lower()
        repos = [
            (repo, count)
            for repo, count in merged_counts.items()
            if repo.split("/", 1)[0].lower() == org
        ]
        repos.sort(
            key=lambda kv: (
                0 if kv[0].split("/", 1)[1].lower() == org else 1,
                -kv[1],
                kv[0].lower(),
            )
        )
        names = [repo.split("/", 1)[1] for repo, _ in repos]
        return join_sentence([f"`{name}`" for name in names])

    def replace_marker(match: re.Match) -> str:
        kind = match.group(1)
        value = match.group(2).strip()
        if kind == "merged":
            rendered = merged_value(value)
        elif kind == "projects":
            rendered = projects_value(value)
        elif kind == "repo":
            rendered = repo_link(value)
        elif kind == "repo-name":
            rendered = repo_name(value)
        else:
            rendered = repo_list(value)
        return f"<!-- {kind}:{value} -->{rendered}<!-- /{kind} -->"

    updated = MARKER_RE.sub(replace_marker, text)

    other_block = render_other_block(merged_counts, open_counts, curated_repos)
    if OTHER_RE.search(updated):
        updated = OTHER_RE.sub(lambda _: other_block, updated)

    if updated != text:
        README.write_text(updated, encoding="utf-8")
        print("README.md updated")
    else:
        print("README.md already up to date")


if __name__ == "__main__":
    main()
