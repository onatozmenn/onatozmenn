<p align="center">
  <img src="koi/koi.gif" width="320" alt="A pixel-art koi drawn from my GitHub activity" />
</p>

<p align="center"><sub>A koi drawn from my GitHub activity, redrawn every day.</sub></p>

# Onat Özmen

I'm Onat Özmen, an Information Systems and Technologies student at Bilkent
University in Ankara, graduating in June 2027. I like the parts of software that
are hard to fake: compilers, transport buffers, and the edge cases that only
show up when something goes wrong.

AI started for me at Microsoft. In 2025 I interned there on an external project,
building [ZintelAI](https://github.com/onatozmenn/zintelai), an end-to-end RAG
product search platform on Azure OpenAI. It was my first real AI project, and it
is where I learned how retrieval, embeddings and the rest of a RAG stack fit
together.

That internship made me want to go deeper, so I did: I wrote Deed, a programming
language in Rust, built Muddei and the projects below, and started fixing things
in other people's code. Since then <!-- merged:external -->424<!-- /merged -->
of my pull requests have been merged across
<!-- projects:external -->17<!-- /projects --> open-source projects, including
OpenHands, Docker's agent runtime, dreamshift and Multipass.

In 2026 I went back to Microsoft for a second internship, this time building
agent solutions with the Microsoft 365 Agents Toolkit and Copilot Chat. Most of
my free time now goes to open source and Atlas, our graduation project.

### Projects

- **[Muddei](https://muddei.com)**: Turkish legal research. One router searches
  Yargıtay and Danıştay decisions, AYM rulings, legislation and regulators such
  as Rekabet, KVKK and BDDK, then returns numbered sources. Answers pass through
  a citation audit that looks up each case number and shows the closest matching
  passage; if the audit is still not clean after one limited repair, the answer
  is not shown. A private vault (Kasa) and workspaces handle a lawyer's own
  documents. Python, FastAPI, TypeScript.
- **[Deed](https://github.com/deed-lang/deed)**: a programming language for code
  that agents write and humans review. A function's signature states its
  contracts, the effects it may perform and the capabilities it needs, so the
  compiler can refuse a program that reaches outside its authority. The Rust
  toolchain ships as one binary with an interpreter, a WebAssembly backend, a
  formatter, a test runner, a language server and `deed mcp`, an MCP server that
  lets a coding agent ask the compiler the same questions an editor would.
  `deed test` generates property tests from contracts, and `deed review` returns
  a receipt when a patch adds authority or weakens a promise.
- **[KlinikMCP](https://github.com/onatozmenn/klinik-mcp)**: an MCP server for
  Turkish doctors and pharmacists. Its 18 tools cover TİTCK records and patient
  leaflets, SGK reimbursement and equivalents, foreign supply, drug labels,
  interactions and creatinine clearance, using official sources including TİTCK,
  SGK, openFDA, NLM RxClass, PubMed and DDInter. Python, FastMCP, Docker.
- **[sold](https://github.com/onatozmenn/sold)**: a provenance-aware toolkit for
  Turkish property research. It brings UYAP judicial auction records and
  official TCMB and TÜİK series together, and its Sale Atlas sets court
  appraisal values next to final sale prices. A separate structural prototype
  models negotiated resale prices with generalized Nash bargaining and documents
  its assumptions and limits. Python.
- **[Audio Transcription](https://audio-transcription.app)**: free transcription
  with no sign-up. On desktop the audio stays in the browser and runs locally on
  WebGPU (Moonshine for English, Whisper Small for other languages) with a WASM
  fallback. On mobile a cloud fallback handles long recordings and deletes the
  temporary audio after the result comes back. 12 languages, 9 file formats,
  exports to TXT, JSON, DOCX and PDF. Next.js, React, TypeScript.
- **[Atlas](https://github.com/atlas-depot/atlas)**: our graduation project, a
  personal assistant for notes, connected sources and useful memory. I built the
  WorkOS browser sign-in and the protected API session boundary, the notes and
  account lifecycle, projection of notes into source-addressable passages, and
  follow-up conversations that stay inside a bounded, source-safe context.
  React, TypeScript, Hono, PostgreSQL.

### Open source

I like fixing the unglamorous edges of tools I use. Most of my PRs start from
reading the code and noticing that one path handles a case and its sibling does
not.

- **[OpenHands](https://github.com/search?q=author%3Aonatozmenn+org%3AOpenHands+type%3Apr+is%3Amerged)**:
  <!-- merged:openhands -->19<!-- /merged --> merged PRs across
  <!-- repo-list:org:OpenHands -->`OpenHands`, `software-agent-sdk`, `extensions` and `docs`<!-- /repo-list -->.
  The work is mostly agent lifecycle and failure handling: keeping a
  conversation alive when an MCP server fails to start, failing closed when
  `settings.json` cannot be read, adding a stop operation for a single Bash
  command, forwarding ACP data-dir isolation, shipping the browser recording
  helpers in the Python wheel, and prompt-based evaluation for hooks.
- **<!-- repo:dreamshiftdev/dreamshift -->[dreamshift](https://github.com/dreamshiftdev/dreamshift)<!-- /repo -->**:
  <!-- merged:dreamshiftdev/dreamshift -->345<!-- /merged --> merged PRs since
  December 2026. The fixes are small and concrete: non-UTF-8 files open as
  binary instead of lossy text, an emoji before a search match no longer shifts
  the highlight, IME composition no longer closes the New group in to-dos, a
  forked session cuts at the chosen message, undo restores the previous time
  zone, handover carries open to-dos and worker tasks to the new owner, and
  contact suggestions find accented names typed without accents. I also added
  unit tests for several helpers in `kit/lib`.
- **<!-- repo:docker/docker-agent -->[docker-agent](https://github.com/docker/docker-agent)<!-- /repo -->**:
  <!-- merged:docker/docker-agent -->5<!-- /merged --> merged PRs, including
  persisting sub-sessions alongside existing session rows, treating `run_skill`
  as a delegation wrapper, adding API flavor classification to the provider
  catalog, and opt-in compatibility probes for message merging.
- **[<!-- repo-name:modelcontextprotocol/rust-sdk -->rust-sdk<!-- /repo-name -->](https://github.com/modelcontextprotocol/rust-sdk/pull/1049)**:
  bounded the incoming line buffer in `AsyncRwTransport`, so an unterminated
  line cannot exhaust memory.
- **[<!-- repo-name:canonical/multipass -->multipass<!-- /repo-name -->](https://github.com/canonical/multipass/pull/5096)**:
  added wildcard support to instance-to-host transfers in C++.
<!-- other-prs:start -->
- Other merged PRs landed in [zeynepdorukk/Glorisk](https://github.com/zeynepdorukk/Glorisk) (41), [EfeDurmaz16/MoviesMicroservices](https://github.com/EfeDurmaz16/MoviesMicroservices) (3), [iflytek/astron-agent](https://github.com/iflytek/astron-agent) (2), [praxis-proxy/ai](https://github.com/praxis-proxy/ai) (2), [christopherkarani/ryk](https://github.com/christopherkarani/ryk) (1), [deepset-ai/haystack](https://github.com/deepset-ai/haystack) (1), [egoist/waku](https://github.com/egoist/waku) (1), [elastic/cli](https://github.com/elastic/cli) (1) and [punkpeye/awesome-mcp-servers](https://github.com/punkpeye/awesome-mcp-servers) (1).
- I also have open PRs in [linedesk/linedesk](https://github.com/linedesk/linedesk) (5), [BerriAI/litellm](https://github.com/BerriAI/litellm) (3), [elastic/cli](https://github.com/elastic/cli) (3), [dreamshiftdev/dreamshift](https://github.com/dreamshiftdev/dreamshift) (2), [OpenHands/software-agent-sdk](https://github.com/OpenHands/software-agent-sdk) (2), [modelcontextprotocol/csharp-sdk](https://github.com/modelcontextprotocol/csharp-sdk) (1) and [OpenHands/automation](https://github.com/OpenHands/automation) (1).
<!-- other-prs:end -->

### Tools

Python, TypeScript, Rust and Go are what I use most, with C# and C++ when a
project calls for them. Day to day that means FastAPI, React, Next.js,
PostgreSQL, Docker, MCP and Azure OpenAI.

### Contact

[Portfolio](https://onatozmenn.github.io/) · [LinkedIn](https://www.linkedin.com/in/onat-ozmen/) · [Email](mailto:onatozmen44@gmail.com)

### Recent open-source pull requests

<!-- prs:start -->
- [Dictation: find the Apple Speech helper built after the service started](https://github.com/dreamshiftdev/dreamshift/pull/8699) on **dreamshiftdev/dreamshift**
- [Folder auto: find explicitly named folders whose path contains a space](https://github.com/dreamshiftdev/dreamshift/pull/8603) on **dreamshiftdev/dreamshift**
- [Undo: a queued message sent while its files uploaded is still taken back, with its files](https://github.com/dreamshiftdev/dreamshift/pull/8399) on **dreamshiftdev/dreamshift**
- [Notifications: allowing or blocking the site updates App's notification state again](https://github.com/dreamshiftdev/dreamshift/pull/8235) on **dreamshiftdev/dreamshift**
- [Notifications: clicking a teammate notification opens that chat, like a Needs you one](https://github.com/dreamshiftdev/dreamshift/pull/8186) on **dreamshiftdev/dreamshift**
- [Fix blank production site and harden org/API access](https://github.com/zeynepdorukk/Glorisk/pull/41) on **zeynepdorukk/Glorisk**
<!-- prs:end -->

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/onatozmenn/onatozmenn/output/snake-dark.svg">
    <img alt="Contribution snake" src="https://raw.githubusercontent.com/onatozmenn/onatozmenn/output/snake-light.svg" width="100%">
  </picture>
</p>

<p align="center"><sub>Contribution graph, redrawn every week.</sub></p>
