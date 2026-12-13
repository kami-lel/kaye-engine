# Kaye Engine: Support for Anthropic Claude

Export your corpus to Claude as plugins, Agent Skills, or a system prompt with `kaye-engine claude` (alias `a`). Every non-internal exportable is rendered.

## Choose a Subcommand

| Goal | Command | Alias |
| --- | --- | --- |
| Upload a plugin to Claude Desktop | `claude plugin -z` | `claude p` |
| Get a plugin folder to load locally | `claude plugin` | `claude p` |
| Export every skill into `~/.claude/skills` | `claude skills` | `claude s` |
| Get an installable marketplace folder | `claude marketplace` | `claude m` |
| Set up Claude Code in the terminal | `claude code` | `claude c` |
| Set up the Claude Code VS Code Extension | `claude vs-code-extension` | `claude v` |
| Print the User System Prompt | `claude user-system-prompt` | `claude usp` |

> [!NOTE]
> For OpenAI Codex, the same shape lives under `kaye-engine codex`: see [codex-doc.md](codex-doc.md).

> [!NOTE]
> To export chosen skills into a folder you name, use the top-level `kaye-engine skill NAME... FOLDER` (or `--all`) instead of `claude skills`.

### plugin

Writes one plugin per consumer, with one skill per exportable.

```bash
kaye-engine claude plugin              # ~/.claude/plugins/PLUGIN_NAME/
kaye-engine claude plugin FOLDER       # FOLDER/PLUGIN_NAME/
kaye-engine claude plugin -z           # default consumer's .zip
kaye-engine claude plugin -z . -a      # one .zip per consumer
kaye-engine claude plugin -z . --consumer A B   # only A, B zips
```

- `-z`, `--zip`: write upload-ready zips instead of folders
- `--consumer CONSUMER [CONSUMER2 ...]`, `-a`/`--all`: pick consumers, default: the default one; give FOLDER first
- `--no-version`: drop the version from the zip name; zips are named as release assets are

### skills

Writes every exportable as its own skill folder.

```bash
kaye-engine claude skills              # ~/.claude/skills/
kaye-engine claude skills FOLDER
kaye-engine claude skills -z           # one .zip per skill
```

### marketplace

Wraps every consumer's plugin in one marketplace named after the repo (`set_repo_name`), so `kaye-library` writes `kaye-library` and another repo writes its own name, never clobbering each other. Add the resulting folder in Claude's marketplace settings.

```bash
kaye-engine claude marketplace         # ~/.claude/REPO/
kaye-engine claude marketplace FOLDER
```

### code

Sets up Claude Code: writes `CLAUDE.md` (the User System Prompt) and every consumer's plugin.

```bash
kaye-engine claude code                # into ~/.claude
kaye-engine claude code CLAUDE_FOLDER
```

### vs-code-extension

Does what `code` does for the VS Code extension, but wraps plugins in a marketplace, registers it, and enables its plugins; steps in [Use in the Claude Code VS Code Extension](https://github.com/kami-lel/kaye-library/blob/dev/docs/claude-usage-doc.md#use-in-the-claude-code-vs-code-extension).

```bash
kaye-engine claude vs-code-extension
kaye-engine claude vs-code-extension CLAUDE_FOLDER
```

### user-system-prompt

Prints the Chat prompt to stdout; nothing is written unless you redirect it.

```bash
kaye-engine claude usp > ~/.claude/CLAUDE.md
kaye-engine claude usp -c > ~/.claude/CLAUDE.md   # also append the Coder prompt
```

Here `-c` means `--coder`; the comment toggle is long-form only (`--comment`/`--no-comment`).

## Build GitHub Release Assets

`build-github-release-assets` is a top-level command, not a `claude` subcommand. One run writes every release asset of the consumer project into `OUTPUT`, for a release workflow to attach to a GitHub Release. Run it from the consumer's console script, which registers the consumers, the repo name, and the repo version:

```bash
CONSUMER_CLI build-github-release-assets dist
```

- `OUTPUT`: the one required argument, the destination folder; there is no `-o` and no consumer argument
- one Claude Desktop plugin `.zip` per plugin consumer of the process, built as `claude plugin -z` builds it
- the VS Code installer for Windows (`.zip`) and for Linux (`.run`): one click puts the current `CLAUDE.md` and every plugin into `~/.claude/`, registers the marketplace, and enables the plugins, with no Kaye Engine on the user's machine; the steps are in [Installer Algorithm](installer-algorithm-doc.md#claude-vs-code-plugin). Windows: extract the zip, double-click `install.cmd`. Linux: `bash NAME.run`. Both take no option. To remove: delete the `REPO/` folder and its keys in `settings.json`
- the User System Prompt as 2 `.md` files for marketplace users to paste by hand: `-chat` (Chat Blueprint, as `user-system-prompt`) and `-coder` (Chat + Coder, as `user-system-prompt -c`)
- the Grok installer for Windows (`.zip`) and for Linux (`.run`), placing the Grok prompt and plugins into `~/.grok/`; `--agents-window` also places the Agents Window plugins; details in [grok-doc.md](grok-doc.md)
- the Grok System Prompt as 2 `.md` files for the terminal, and 2 for the Agents Window, which the user pastes into Customize, Rules: `-chat` and `-coder`
- the installers always render for the `claude-vsc` surface; `--surface` applies to the zips and the prompts only
- `--dry-run` lists every asset and writes nothing
- it takes the [render flags](#render-flags) below

Every file is named `REPO-VERSION-TYPE[-X].ext`:

| part | value |
| --- | --- |
| `REPO`, `VERSION` | the repo name and version the consumer project registered with `set_repo_name` and `set_repo_version` |
| `TYPE` | `claude-desktop-plugin`, `claude-vsc-installer` or `claude-system-prompt`; Grok: `grok-installer`, `grok-system-prompt` or `grok-window-system-prompt` |
| `-CONSUMER` | a plugin zip only; left out for the default consumer (`set_default_consumer`), so the name never repeats the repo name |
| `-OS` | an installer only: `Win` (`.zip`) or `linux` (`.run`) |
| `-VARIANT` | a system prompt only: `chat` or `coder` (`.md`) |

An unset repo name, repo version, or default consumer exits 1 before anything is written. `claude plugin` takes `--consumer CONSUMER [CONSUMER2 ...]` or `-a`/`--all`; neither means the default consumer, and an unknown name exits 1 listing the valid ones.

## Build the Marketplace Repo

`build-github-marketplace OUTPUT` writes one marketplace repo root, `REPO-marketplace`, holding a Claude, a Codex, a Grok and a Grok Agents Window marketplace, for a release workflow to push to a public repo; users then run `/plugin marketplace add OWNER/REPO-marketplace`. It writes only `.claude-plugin/`, `.agents/`, `.grok-plugin/`, `.cursor-plugin/` and `plugins/`, so a hand-written `README.md` stays. Details in [codex-doc.md](codex-doc.md#marketplace-repo) and [grok-doc.md](grok-doc.md).

## Render Flags

Every subcommand takes the same render flags, explained in [render-profile-doc.md](render-profile-doc.md); `user-system-prompt` lacks only `-n`, since it writes nothing:

- `-s`, `--sparseness`: blank-line policy
- `--comment`/`--no-comment`: show or omit the generated-by comment
- `--variant`, `-i`/`--conditional-sidecar`: extra variants and sidecars to include
- `--reverse-order`: reverse sibling order
- `-u`, `--surface`: render profile to target, see [Surfaces](#surfaces)
- `-n`, `--dry-run`: report every write, write nothing
- `-v`, `-q`, `-V`, `-Q`: verbosity

## Surfaces

A **surface** is a target Kaye Engine renders for, since different apps offer different tools. Claude has 2: `claude` for the chat apps and Claude Code in the terminal, and `claude-vsc` for the VS Code extension. Each subcommand picks its own surface unless you pass `--surface`; see [render-profile-doc.md](render-profile-doc.md#surfaces).

## Setup for Consumer Packages

Every command needs the consumer package to register itself first; without it, the command logs a critical error and exits 1.

- Consumer: call `register_consumer(display_name, canonical_name, version)` once. The canonical name is the plugin name and must equal the installed distribution name
- Console command: call `set_entry_consumer(canonical_name)` and `setup_claude_cli(...)` during setup
- Release and `claude plugin`: call `set_repo_name(name)`, `set_repo_version(version)`, and `set_default_consumer(canonical_name)`; `build-github-release-assets` and a bare `claude plugin` exit 1 without them
- Chat and Coder: `code`, `vs-code-extension`, `user-system-prompt`, and `build-github-release-assets` also need the Chat and merged Coder exportable names passed to `setup_claude_cli(...)`; the merged Coder should list Chat as a dependency

## Editing the Corpus

1. Edit a corpus Markdown file in the consumer package.
2. Run `kaye-engine blueprint validate`.
3. Export again with the `claude` subcommand you use.
