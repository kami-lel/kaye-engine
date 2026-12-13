# Kaye Engine: Installer Algorithm

One spec per install target: every implementer of a target follows it and
differs only in tooling. A change goes through this doc first, then each
implementer, then the parity test. Targets so far: [Claude VS Code
Plugin](#claude-vs-code-plugin) and [Grok Build](#grok-build).

## Claude VS Code Plugin

Places a **payload** (`CLAUDE.md` plus the marketplace folder, from
`generate_vs_code_payload`) into an existing `.claude/` folder, registering
the marketplace and enabling its plugins with no manual step. Checked by
hand: with both `settings.json` keys written and VS Code restarted, the
plugins show installed and enabled.

### Implementers

| implementer | claude folder | payload from |
|---|---|---|
| `place_vs_code_payload` (`vs_code/place.py`, run by `claude vs-code-extension`; Python) | `CLAUDE_FOLDER`, default `~/.claude` | stage 1 output in a temp folder |
| `place-payload-into-claude-folder.ps1` (Windows installer, run by `install.cmd` from `src\`; PowerShell) | `%USERPROFILE%\.claude` | `payload\` beside `src\` |
| `install.sh` (Linux installer; bash and `python3`) | `$HOME/.claude` | `payload/` extracted to a temp folder |

`install.sh` stops first, with a plain message, when `python3` is absent.
`settings.json` is edited as text, never re-serialized: every byte outside
the inserted or replaced span stays, so installed results are compared as
bytes. The edit rules, and the golden vectors every implementer must pass,
are in [Settings Merge](#settings-merge).

### Pseudo Code

Nothing names a consumer: all names come from the payload at run time.

```python
def place(P, C):
    # P: payload folder, holds CLAUDE.md and the marketplace folder
    # C: Claude folder, the install target (e.g. ~/.claude)

    # 0 locate
    folders = [d for d in P.iterdir()
               if (d / ".claude-plugin/marketplace.json").is_file()]
    if len(folders) != 1:
        raise SystemExit("expected exactly 1 marketplace folder in payload")
    M = folders[0].name  # marketplace folder name

    # 1 preflight: no write before every check passes
    if not (P / "CLAUDE.md").is_file():
        raise SystemExit("payload has no CLAUDE.md")
    manifest = load_json(P / M / ".claude-plugin/marketplace.json")
    # load_json raises SystemExit("... is not valid JSON") on bad JSON
    NAME = manifest["name"]  # marketplace name, keys settings.json
    if NAME != M:
        raise SystemExit("marketplace name differs from its folder name")
    PLUGINS = [p["name"] for p in manifest["plugins"]]  # every plugin
    if not PLUGINS or not all(isinstance(n, str) for n in PLUGINS):
        raise SystemExit("marketplace lists no plugin, or one has no name")
    text = read_text(C / "settings.json") if exists else ""
    # read_text: UTF-8, a leading BOM stripped, newlines untouched
    settings = parse_json(text) if text.strip() else {}
    # parse_json raises SystemExit("... is not valid JSON") on bad JSON
    if not is_dict(settings) or not all(
        is_dict(settings.get(k, {}))
        for k in ("extraKnownMarketplaces", "enabledPlugins")
    ):
        # an unreadable settings.json is never overwritten
        raise SystemExit("settings.json has a key of the wrong type")
    C.mkdir(exist_ok=True)

    # 2 CLAUDE.md
    new, old = P / "CLAUDE.md", C / "CLAUDE.md"
    if not old.exists():
        write(old, new.read_bytes())
        print("CLAUDE.md: created")
    elif old.read_bytes() != new.read_bytes():
        bak = unique(C / f"CLAUDE.md.{TS}.bak")  # TS: local YYYYMMDDHHMMSS
        # unique() adds -2, -3 on a name clash
        copy(old, bak)
        replace_via_temp(old, new.read_bytes())
        print(f"CLAUDE.md: replaced, backup {bak.name}")
    else:
        print("CLAUDE.md: unchanged")

    # 3 marketplace swap
    if (C / M).exists() and same_tree(C / M, P / M):
        print(f"{M}/: unchanged")
    else:
        tmp = C / f"{M}.n-{RANDOM6}"  # short sibling temp names keep
        old = C / f"{M}.o-{RANDOM6}"  # the path under Windows MAX_PATH
        copy_tree(P / M, tmp)  # Windows: extended-length \\?\ paths
        try:
            swap_in(tmp, C / M, old)  # old folder renamed aside
        except OSError:
            restore_old(C / M)  # old folder renamed back, temp removed
            raise SystemExit("could not replace marketplace folder, is "
                             "a file in it open in another program?")
        try:
            delete_tree(old)
        except OSError:
            # a handle held by VS Code or a scanner: never fatal, step 4
            # must still run; the leftover is named so it can be removed
            print(f"warning: could not delete {old.name}, remove it later")
        print(f"{M}/: replaced")

    # 4 settings.json: text edit, see Settings Merge
    path = str((C / M).resolve())
    new_text, added = merge_settings_text(text, NAME, PLUGINS, path)
    if added:
        parse_json(new_text)  # an edit that no longer parses aborts here
        replace_via_temp(C / "settings.json", encode(new_text, bom))
        # UTF-8, the file's own BOM state and newline style
        print("settings.json: added " + ", ".join(added))
    else:
        print("settings.json: unchanged")

    # 5 done
    print("restart VS Code")
```

### Settings Merge

`merge_settings_text(text, NAME, PLUGINS, path)` returns the edited text and
what it added. It parses once, to validate (the 2 keys, when present, are
objects), then a scanner walks the original text, skipping strings and
nesting, to locate member and value spans; it never decodes and re-encodes
the file. Edits apply one at a time, in this order:

| situation | edit |
|---|---|
| no file, or only whitespace | start from `{}` plus a newline |
| `extraKnownMarketplaces` or `enabledPlugins` absent | insert `"key": {}` as the root's last member |
| `NAME` not in `extraKnownMarketplaces` | insert the entry as its last member |
| `NAME` there, `source.source` is `directory`, `source.path` differs | replace that one string literal |
| `NAME` there, any other shape | keep it, warn |
| `PLUGIN@NAME` not in `enabledPlugins` | insert `"PLUGIN@NAME": true` as its last member; an existing key, `false` included, stays |

Inserting after a last member copies the whitespace run before that
member's key, so indent and line breaks match; a first member goes on its
own line, one unit in from the parent (the unit is the indent of the root's
first member, else 2 spaces). A file with no newline gets compact members
(`"k": v`, nested `{"k": v, ...}`, no line breaks). New newlines follow the
file (`\r\n` if it has any, else `\n`); a BOM is kept if present, never
added. The golden vectors are `tests/cli/settings-merge-vectors.json`.

Step 4 is the last of 3 writes and not atomic with the first 2: when it
fails, the message says the prompt and marketplace are placed and that a
rerun is safe.

### Idempotence and Differences

A second run over the same payload reports `unchanged` throughout, writes
nothing, and makes no `.bak`. A `.o-*` folder left by a locked delete
stays where it is; nothing reads it. A changed `CLAUDE.md` makes a new `.bak`
each run. The engine alone honors `--dry-run` (steps 2 to 4 report their
verdict, write nothing) and takes `CLAUDE_FOLDER`.

### Log Output

The `print` lines in the pseudo code are the scripts' own wording; they
are not part of the algorithm, and the parity test compares the installed
result, never the output. The engine reports through kamilog instead, at
`-V`, so a run can be followed step by step:

- one `ENTER` line per phase (preflight, `CLAUDE.md`, marketplace swap,
  `settings.json`), one `DEBUG` line per passed check
- each sibling temp write and rename as `tmp` and `mv` lines, the backup
  as a `cp` line
- before the marketplace swap, one line per added (`new`), changed (`owr`)
  and removed (`del`) file, and a count; then the temp copy, the move of the
  old folder aside, the move into place and the delete of the old folder,
  with an `undo` line when the old folder is restored
- one `new` line per `settings.json` key added, one `SKIP` line per key
  kept

A dry run prints the same lines under the `dry` badge and touches nothing.

## Grok Build

Places a **payload** (`AGENTS.md` and the plugin folders, from the Grok
exporters) into an existing `.grok/` folder, and enables its plugins with a
text edit of `config.toml`. The terminal `grok` plugins go in
`GROK_FOLDER`; the Agents Window plugins go in `CURSOR_FOLDER`, and only with
`--agents-window`, because `~/.cursor/` also belongs to the Cursor editor.

`grok plugin enable` cannot do this step: it refuses a plugin not installed
through `grok plugin install`, so the placed plugins are enabled by text.

### Implementers

| implementer | grok folder | cursor folder | payload from |
|---|---|---|---|
| `place_grok_payload` (`cli/grok/build/place.py`, run by `grok build`; Python) | `GROK_FOLDER`, default `$GROK_HOME` or `~/.grok` | `CURSOR_FOLDER`, default `~/.cursor`, `--agents-window` only | payload folder from the export stage |
| `place-payload-into-grok-folder.ps1` (Windows installer, run by `install-grok.cmd` from `src\`; PowerShell) | `%USERPROFILE%\.grok` | `%USERPROFILE%\.cursor` (assumed) | `payload\` beside `src\` |
| `install-grok.sh` (Linux installer; bash and `python3`) | `$GROK_HOME` or `$HOME/.grok` | `$HOME/.cursor`, `--agents-window` only | payload extracted to a temp folder |

The config edit is plain text in all 3, with no TOML library: `tomllib` is
absent from older `python3`, so `install-grok.sh` must run without it. Every
byte outside the inserted span stays, as for `settings.json`.

### Payload

```text
PAYLOAD/
├── AGENTS.md                      # Chat + Coder, surface grok
├── plugins/NAME/                  # .grok-plugin/plugin.json, skills/
└── window/
    ├── user-rules.md              # Chat + Coder, surface grok-window
    └── plugins/NAME/              # .cursor-plugin/plugin.json, skills/
```

### Steps

Each step runs after the last passes; a failure before step 2 writes nothing.

1. preflight: check the whole payload and `config.toml` before any write
2. `AGENTS.md`: create; back up and replace when it differs; leave when equal
3. each `plugins/NAME`: swap atomically into `GROK_FOLDER/plugins/`; other
   plugins untouched
4. `config.toml`: text edit, below
5. only with `--agents-window`: swap each `window/plugins/NAME` into
   `CURSOR_FOLDER/plugins/local/`; copy `user-rules.md` beside `AGENTS.md` as
   `kaye-user-rules.md`; print the paste step (User Rules live in the Agents
   Window UI, not on disk)
6. when `~/.claude/CLAUDE.md` exists and `[compat.claude] agents` is not
   `false`, print the 2 lines to add to `~/.grok/config.toml`. Grok loads
   that file too, so both prompts reach it; the installer never changes
   that setting

A second run over the same payload reports `unchanged` throughout, writes
nothing, and makes no `.bak`. A changed `AGENTS.md` makes a new `.bak` each
run. `--dry-run` reports every verdict and writes nothing.

### Config Edit

`config.toml` is edited as text. The plugins are enabled by adding their
names to `enabled` under `[plugins]`; a name in `disabled` stays off, and
the installer warns.

| situation | edit |
|---|---|
| no file, or blank | write `[plugins]` with `enabled` |
| no `[plugins]` table | append it at the end |
| table without `enabled` | insert the key under the header |
| `enabled` array, 1 line or many | append the missing names |
| name in `disabled` | leave it, warn |
| inline table, dotted key, or unreadable | change nothing, print the lines to add |

Comments, line endings and a BOM stay as they are. The golden vectors every
implementer must pass are `tests/cli/grok-config-merge-vectors.json`: Python,
the Linux script and PowerShell all bind to them.

### Differences

The Agents Window gets no tool names, because xAI documents none: its prompt
is the `grok-window` surface, with Fallback text where a tool would be named.
The Windows path for `~/.cursor` is assumed, not documented, and is checked
in real clients only.
