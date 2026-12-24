# Kaye Engine README

> Consistent AI Agent Identity, powered by rigorous prompt engineering

Kaye Engine parses a plain Markdown file, as the structured single source of truth for LLM instructions, then renders scenario-ready prompt assets through blueprints, a programmatic API, and a CLI.

### ✨ Features

- 📌 single Source Of Truth for an LLM's prompt assets
- ⚙️ generate scenario-ready prompts from blueprints and templates
- 🐍 programmatic Python API for listing, previewing, and generating prompts
- 💻 CLI for quick local generation and inspection
- 🧭 Continue export: write every exportable into a `~/.continue` folder as an always-apply/conditional rule or an invokable prompt
- 🪽 Hermes export: write a Hermes home directory in one command: a root `SOUL.md`, one `SOUL.md` per profile, and every exportable as an Agent Skill, for the default profile and each named one
- 🧩 Agent Skills export: write every exportable, or just the ones you name, as Agent Skill folders or `.zip`s
- 🤖 Codex export: write every exportable to OpenAI Codex as a plugin per consumer, a marketplace, Agent Skills in `~/.agents/skills`, or a global prompt for `~/.codex/AGENTS.md`
- 🌌 Grok export: write every exportable to xAI Grok as a plugin per consumer, a marketplace, Agent Skills in `~/.grok/skills`, or a global prompt for `~/.grok/AGENTS.md`; `grok build` places it all in one command, for the terminal and, opt-in, the Agents Window
- 📤 GitHub Release build: write every release asset with `build-github-release-assets OUTPUT`: a plugin `.zip` per consumer, one-click VS Code installers for Windows and Linux, and the system prompt as 2 `.md` files
- 🏪 GitHub Marketplace build: write one marketplace repo root with `build-github-marketplace OUTPUT`, which Claude, Codex and Grok add by URL
- 🔄 Open WebUI sync: push every exportable into a running Open WebUI server as an Agent Skill, creating, updating, and (optionally) pruning to match
- 🔌 pluggable mechanism: any number of consumer packages share one process, each registering its identity (`register_consumer(...)`), its corpus, abbreviations, and blueprints, and exporting as its own plugin under one marketplace named after the repo












## 📦 Install

Python 3.11 or newer. Install a release straight from GitHub, with `vX.Y.Z` the release tag:

```bash
pip install git+https://github.com/kami-lel/kaye-engine.git@vX.Y.Z
kaye-engine --help
```

The engine is a mechanism: it holds no prompt text of its own. Install it with a consumer package that supplies the corpus, such as [kaye-library](https://github.com/kami-lel/kaye-library), which pulls the engine in as a dependency and brings its own command; to work on the engine itself, clone the repository and run `pip install -e '.[dev]'`.

## 🧩 Core Concepts

### 📄 Prompt Corpus

The **Prompt Corpus** is a structured Markdown document that defines identity, roles, rules, styles, and references — the authoritative Source Of Truth used to generate prompts for different scenarios. `kaye-engine` does not bundle one itself; it only provides the parsing mechanism (`register_corpus_under_node()` / `load_corpus_tree()` / `get_corpus_tree()`) that callers use to register file and/or literal-content sources under nodes of the tree, then build and hold the one corpus a process uses.

Q.v. [Prompt Corpus Format documentation](docs/corpus-doc.md) for the heading-to-tree mapping and full Markdown syntax.

----

Other core concepts:

- 🎭 role: task-specific **Behavior Profile** inside the corpus shaping response style and scope
- 📝 prompt: final **Rendered Text** tailored to a context and ready for direct use
- 🌲 blueprint: frozen **Selection Value** of corpus node paths that controls which corpus parts are rendered, edited through pure functions and storable as JSON — Q.v. [Prompt documentation](docs/prompt-doc.md#prompt-blueprint)
- 📦 exportable: **Registry Entry** unifying blueprints and abbreviation/glossary groups under one exportable name — Q.v. [`Exportable` registry documentation](docs/exportable-registry-doc.md)
- 🔀 dynamic node: corpus node whose content is **Generated** at render time — Q.v. [Dynamic Node documentation](docs/dynamic-content-doc.md)
- 🗂️ sidecar node: corpus node holding structured **Metadata** about its parent — Q.v. [Sidecar Node documentation](docs/sidecar-doc.md)
- 🧰 affordance / variant: capability **Family** (affordance) w/ concrete **Implementation** (variant), auto-checkmarked present/absent per render, each w/ a **Remark** listed by `kaye-engine afd`/`var` — Q.v. [Affordance documentation](docs/sidecar-doc.md#affordance)
- 🎚️ render profile: layerable bundle of **Render Settings** (sidecars, variants, mode, sparseness, comment) shared by the API and every rendering CLI command — Q.v. [Render Profile documentation](docs/render-profile-doc.md)

To create a consumer of your own in Python, on the engine alone or on top of [kaye-library](https://github.com/kami-lel/kaye-library), follow the [Consumer documentation](docs/consumer-doc.md).

The `(decode-only-abbr)` dynamic node reads its meanings from an `abbrs.json` file loaded via `populate_abbr_data_with_json_file`/`get_abbr_data` — kaye-engine bundles no copy of its own; a separate consumer package supplies and loads the real file. Q.v. [`abbr_collection` documentation](docs/abbrs-doc.md) for its schema, top-level functions, and where abbreviations are used.



































## Usage

### Programmatic API

The **Kaye Engine Programmatic API** provides *Python programmatic access* to list corpus entries, preview sections, and generate concrete prompts.

Q.v. [Kaye Engine: `prompt` module Documentation](docs/prompt-doc.md)













### Python CLI

A simple **Kaye Engine Python CLI** is provided, exposed as the `kaye-engine` command
once installed (or run as `python -m kaye_engine`):

```bash
kaye-engine --help
kaye-engine blueprint list                # registered blueprint names
kaye-engine blueprint preview my-bp       # a tree of its entries
kaye-engine blueprint render my-bp        # the concrete prompt
kaye-engine blueprint validate my-bp      # exit 0 if sound
kaye-engine blueprint show my-bp -F globs   # summary, or one field
```

Every `blueprint` command takes a registered name, or reads a preview tree
or JSON from stdin when the name is omitted; `preview` and `render` accept
`-D` to leave dependencies out.

The command references for the exporters are at
[`docs/claude-doc.md`](docs/claude-doc.md) (which also covers
`build-github-release-assets`),
[`docs/codex-doc.md`](docs/codex-doc.md) (which also covers
`build-github-marketplace`),
[`docs/grok-doc.md`](docs/grok-doc.md) (which also covers `grok build`),
[`docs/continue-doc.md`](docs/continue-doc.md),
[`docs/hermes-doc.md`](docs/hermes-doc.md) and
[`docs/open-webui-doc.md`](docs/open-webui-doc.md).

The `affordance`, `variant` and `render-profile` commands list their
registries, sharing one flag set (`-r` regex filter, `-c` columns, `-l` cards,
`-N` names only, `-f table|tsv|json`, `-C` no color); every other list mode
(`blueprint list`, `glossary`, `exportable`, `dynamic-substitution`,
`dynamic-node`) takes the same `-r`, `-N`,
`-f` and `-C`. See the
[Render Profile documentation](docs/render-profile-doc.md).













### Using Kaye Engine with Claude

Package Kaye Engine as a Claude Desktop plugin or wire it into the Claude Code
VS Code Extension, which `claude vs-code-extension` registers and enables
in `settings.json` with no manual step.

Q.v. [Using Kaye Engine with Claude documentation](docs/claude-doc.md); the
VS Code Extension command and both one-click installers place their payload
as the [Installer Algorithm documentation](docs/installer-algorithm-doc.md)
specifies.

### Using Kaye Engine with Codex

Export plugins, a marketplace, Agent Skills, or a global prompt to OpenAI
Codex with `kaye-engine codex` (alias `o`); Codex installs plugins only from
a marketplace, which `build-github-marketplace` publishes as one repo shared
with Claude and Grok.

Q.v. [Support for OpenAI Codex documentation](docs/codex-doc.md)

### Using Kaye Engine with Grok

> [!WARNING]
> Grok support is not yet thoroughly tested in the real Grok clients: some steps may not work as described.

Set up the terminal `grok` with `kaye-engine grok build`, which places the
global prompt and enabled plugins into `~/.grok`; add `--agents-window` to
place the Agents Window plugins too, since that also touches `~/.cursor`.

Q.v. [Support for xAI Grok documentation](docs/grok-doc.md)


























## Contributing

Install a working copy with `pip install -e ".[dev]"` and run `pytest` scoped to the area you touch; the tests mirror the source tree under `tests/`. The architecture and its known gaps are mapped in [CONTEXT.md](CONTEXT.md), and the commands and conventions every change follows are in [AGENTS.md](AGENTS.md). A path in, in order:

1. Learn how it fits together: the [Prompt documentation](docs/prompt-doc.md) covers blueprints and the registry, and the [Corpus documentation](docs/corpus-doc.md) the Markdown format
2. Follow a feature outward: [sidecars, affordances and variants](docs/sidecar-doc.md), [dynamic nodes](docs/dynamic-content-doc.md), [abbreviations](docs/abbrs-doc.md), [render profiles](docs/render-profile-doc.md), and the [exportable registry](docs/exportable-registry-doc.md) behind every exporter
3. Check how a change reaches users: the [Claude](docs/claude-doc.md), [Codex](docs/codex-doc.md), [Grok](docs/grok-doc.md), [Continue](docs/continue-doc.md), [Hermes](docs/hermes-doc.md), and [Open WebUI](docs/open-webui-doc.md) exporters each have a document, and the [Installer Algorithm](docs/installer-algorithm-doc.md) is the one spec every VS Code installer follows
4. Build on the engine instead of changing it: the [Consumer documentation](docs/consumer-doc.md) shows how to create a package of your own, or layer one on [kaye-library](https://github.com/kami-lel/kaye-library)
