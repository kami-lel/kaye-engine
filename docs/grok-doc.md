# Kaye Engine: Support for xAI Grok

Export your corpus to Grok as plugins, a marketplace, Agent Skills, or a global prompt with `kaye-engine grok` (alias `k`). Every non-internal exportable is rendered for the `grok` [surface](#surface), and for the `grok-window` surface where it applies.

> [!WARNING]
> Grok support is not yet thoroughly tested in the real Grok clients: some steps may not work as described.

## Choose a Subcommand

| Goal | Command |
| --- | --- |
| Get a plugin folder per consumer | `grok plugin` |
| Get a marketplace Grok can add | `grok marketplace` |
| Export every skill into `~/.grok/skills` | `grok skills` |
| Print the global prompt for `~/.grok/AGENTS.md` (Chat; `-c` adds Coder) | `grok user-system-prompt` |
| Set up Grok in one command | `grok build` |

`plugin`, `marketplace` and `skills` also take `--surface grok-window`, which writes the Agents Window's files; `plugin` and `skills` then require a `FOLDER`, since their default is the terminal's.

`grok build` joins the exporters and the placing step: it writes the prompt and enabled plugins into `GROK_FOLDER` (default `~/.grok`, or `$GROK_HOME` when set). A rerun reports no change.

```bash
kaye-engine grok build [GROK_FOLDER] [--agents-window [CURSOR_FOLDER]]
```

- `--agents-window` is **opt-in**: it also writes `~/.cursor/`, which belongs to the Cursor editor too
- `--dry-run` writes nothing

## Setup for Consumer Packages

Every command needs the consumer package to register itself first; without it, the command logs a critical error and exits 1.

- Consumer: call `register_consumer(display_name, canonical_name, version)` once; the canonical name is the plugin name and must equal the installed distribution name
- Console command: call `set_entry_consumer(canonical_name)` and `setup_grok_cli(chat, merged_coder)` during setup; a command needing an unset name exits 1 with a clear message
- `grok plugin`: call `set_default_consumer(canonical_name)`

## Both Clients

| Client | Prompt file | Plugins | Surface |
| --- | --- | --- | --- |
| Terminal `grok` | `~/.grok/AGENTS.md` | `~/.grok/plugins/` | `grok` |
| Agents Window | pasted by hand into Customize, Rules | `~/.cursor/plugins/local/` | `grok-window` |

- The terminal client carries every Grok tool variant, such as `Grok:run_terminal_command` and `Grok:spawn_subagent`
- The Agents Window gets no tool names, since xAI documents none: content for Claude-only or Grok-only tools renders its Fallback there
- Plugins are off until enabled: `grok build` adds each placed name to `[plugins] enabled` in `config.toml` as a text edit, leaving every other byte as it was

## Release Assets

`build-github-release-assets` adds 6 Grok files, named `REPO-VERSION-TYPE`:

- `grok-installer-Win.zip` and `grok-installer-linux.run`: run `install-grok.cmd`, or `bash NAME.run`; both take `--agents-window`
- `grok-system-prompt-chat.md`, `grok-system-prompt-coder.md`
- `grok-window-system-prompt-chat.md`, `grok-window-system-prompt-coder.md`

How they place files: [installer-algorithm-doc.md](installer-algorithm-doc.md#grok-build).

## Claude Clash

Grok also loads `~/.claude/CLAUDE.md` by default, so the corpus prompt and your Claude prompt would both apply. To stop that, set this in `~/.grok/config.toml`:

```toml
[compat.claude]
agents = false
```

`grok build` never changes this setting. When `~/.claude/CLAUDE.md` exists and the setting is not `false`, it prints these 2 lines for you to add.

## Surface

The `grok` surface carries every `Grok:` variant, `git`, and the image model, plus the `[for Grok]` identity sidecar. The `grok-window` surface carries `git` and the image model, plus `[for Grok]` and `[for Grok Window]`. Tool text goes under a `Grok:` variant, never under `[for Grok]`, so it never reaches the Agents Window. See [render-profile-doc.md](render-profile-doc.md#surfaces).

## Limits

- No Engrams: Grok stores none; Conation and Proprium only, as on Codex
- Grok reads `SKILL.md` with `read_file`: there is no Skill tool
- Descriptions and `when_to_use` are each cut at 1024 characters
- The Agents Window has no documented tool names and no documented Windows path; the Windows path is assumed to be `%USERPROFILE%\.cursor`
- The Agents Window user rules live in Customize, Rules, not on disk: the prompt is pasted by hand
