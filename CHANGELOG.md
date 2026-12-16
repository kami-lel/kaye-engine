# kaye-engine CHANGELOG

[^format]

<!--
todo organize exportable registry,
such that not all calling export all exportable

bug bug continue exporting missing some skills
fixme fixme always apply is unique to continue:
manually add chat & coder, instead by data structure
-->













## [Unreleased]

### Added

- xAI Grok support: `grok` & `grok-window` (Agents Window) surfaces, `Grok:` affordance variants, `image-generation` affordance
- `grok` command group, alias `k`: `plugin`, `marketplace`, `skills`, `user-system-prompt`, `build`; consumers call `setup_grok_cli`; [docs](docs/grok-doc.md)
- `grok build`: global prompt & enabled plugins into `~/.grok`, `--agents-window` also into `~/.cursor`
- `build-github-marketplace`: also writes `.grok-plugin/`, `.cursor-plugin/`, `plugins/grok/`, `plugins/grok-window/`; publish scripts must copy the new folders
- `build-github-release-assets`: 6 Grok files (Windows & Linux installers, 4 prompt files)
- `[affordance] Lack` sidecar: renders when no variant of the affordance is present
- `spreadsheet` affordance with `Claude:GoogleSheets~` variant, on the `claude` and VS Code profiles

> [!WARNING]
> Grok support is not yet thoroughly tested in the real Grok clients: some steps may not work as described

### Changed

- `[affordance] Fallback` sidecar: now renders when any variant is present; [docs](docs/sidecar-doc.md#affordance-sidecars)

> [!WARNING]
> Breaking: rename every affordance `Fallback` node meaning "no tool" to `Lack`, or it renders only when a tool is present

### Deprecated

### Removed

### Fixed

### Security













## 2026-12-01: Patch Release [13.0.3]

### Added

- 4 widget affordances with `Claude:` variants: `chart-display`, `quiz-display`, `translation-display`, `sports-data-fetch`

### Changed

- widget & display `Claude:` variants renamed kebab-case, version suffix dropped; `Claude:places_search` → `Claude:places-search`

> [!WARNING]
> Breaking: corpus sidecars naming old widget variants stop matching; rename before upgrading: `Claude:visualize:show_widget` → `Claude:show-widget`, `Claude:places_map_display_v0` → `Claude:places-map-display`, `Claude:places_list_display_v0` → `Claude:places-list-display`, `Claude:recipe_display_v0` → `Claude:recipe-display`, `Claude:itinerary_display_v0` → `Claude:itinerary-display`, `Claude:step_card_display_v0` → `Claude:step-card-display`, `Claude:options_card_display_v0` → `Claude:options-card-display`, `Claude:comparison_card_display_v0` → `Claude:comparison-card-display`, `Claude:featured_card_display_v0` → `Claude:featured-card-display`, `Claude:product_carousel_display_v0` → `Claude:product-carousel-display`, `Claude:link_preview_display_v0` → `Claude:link-preview-display`, `Claude:weather_fetch` → `Claude:weather-fetch`, `Claude:message_compose_v1` → `Claude:message-compose`, `Claude:places_search` → `Claude:places-search`; `Claude:widgets~` gone

### Removed

- `Claude:widgets~` bundle under `chat-utility`, replaced by the 4 own variants
- dead `settings.json` permission override: `update_settings_json`, `permission_cmds.jsonc`, and the `json5` dependency

### Fixed

- VS Code installers (`vs-code-extension`, Windows `.zip`, Linux `.run`) edit `settings.json` as text: keys differing by case, empty keys, indent, escapes, CRLF and a BOM survive; Windows PowerShell 5.1 rejected or rewrote them, and the Python and Linux routes rejected a BOM
- a locked old marketplace folder no longer aborts the install before `settings.json` is written; the leftover `.o-*` folder is reported
- a `directory` marketplace entry with a stale `source.path` is updated; any other entry is kept
- deep marketplace trees install past Windows `MAX_PATH`; temp folders renamed `.n-` and `.o-`













## 2026-11-23: Patch Release [13.0.2]

### Changed

- Claude identity sidecars renamed `[Claude]` → `[for Claude]`, `[ClaudeVSC]` → `[for Claude VSC]`, matching `[for Hermes]` & `[for Codex]`
- Prompt documentation: `register_leaf` example uses the `Long File` leaf of Header Separation

> [!WARNING]
> Breaking: content keyed on `{[Claude]}` or `{[ClaudeVSC]}`, & `conditional_sidecars` naming `[Claude]`, no longer render; rename to `[for Claude]` / `[for Claude VSC]` before upgrading













## 2026-11-21: Patch Release [13.0.1]

### Added

- `register_corpus_under_node` accepts a conditional sidecar as target, eg `("a", "{for Kaye}")`, so a package adds children to another package's sidecar
- `build-github-release-assets` writes the User System Prompt as 2 `.md` assets, `-claude-system-prompt-chat` & `-coder`, for marketplace users to paste by hand
- `claude plugin --consumer CONSUMER [CONSUMER2 ...]` exports several consumers' plugins, `-a`/`--all` every consumer's

### Changed

- corpus graft refusal narrows to reserved sidecars, affordance sidecars & dynamic nodes
- `claude plugin -z` names zips as `build-github-release-assets` does, `REPO-VERSION-claude-desktop-plugin[-CONSUMER].zip`; `--no-version` drops VERSION only

> [!WARNING]
> Breaking: `claude plugin` loses its `CONSUMER` positional, use `--consumer`; `-z` zip names change & need repo name, repo version & default consumer set, else exit 1; `get_plugin_zip_file_name` gone, `export_plugin_as_zip` needs `zip_stem`; update scripts before upgrading













## 2026-11-18: Major Release [13.0.0]

### Added

- public registration helpers: `bind_registrars(consumer)` (`register_exportable`, `register_prompt`, `register_internal`, `register_abbr_glossary`), `register_node`, `register_leaf`, `mark_as_leaf`, `walk_and_checkmark`, `glossary_blueprint`, `register_md_file_dynamic_substitution`; `description=` on `register_node` & `register_leaf`
- `override_exportable(name, consumer=...)` w/o blueprint re-homes an entry to `consumer`'s plugin
- `override_blueprint(name, blueprint, *, render_profile=None)`: consumer replaces another consumer's internal blueprint, w/ `override_exportable`'s checks

### Changed

- every local marketplace named by repo name (`set_repo_name`), folder `~/.claude/REPO/`, not `kaye-engine`; unset repo name exits 1
- exports building in a temp folder log build & publish phases; scratch lines wear the `tmp` badge; `quiet_deeds()` → `tmp_deeds()`
- `vs-code-extension` merge logs every step at `-V`, dry run too
- `kamilog` pin `v3.0.0` → `v3.0.1`
- runtime dependencies bounded by a major cap
- consumer doc: kaye-library step table drops the dynamic substitution step, 5 steps left

> [!WARNING]
> Breaking: marketplace `kaye-engine` & folder `~/.claude/kaye-engine/` gone; `enabledPlugins` keys `NAME@kaye-engine` go stale, installers never remove them; re-run `a v`, delete the old folder & keys

> [!WARNING]
> Installing 2 repos' marketplaces (e.g. `kaye-library` & another consumer repo) lists plugin `kaye-library` twice, 1 per marketplace; a skill can surface twice

### Fixed

- `-n/--dry-run` now stamps the `dry` badge on `codex plugin`, `codex marketplace`, `codex skills` & `build-github-marketplace`
- `register_md_file_dynamic_substitution` reads UTF-8, not the platform encoding; invalid UTF-8 logs a critical line & exits 1, no traceback













## 2026-11-15: Major Release [12.0.0]

### Added

- `codex` command group (alias `o`), shaped as `claude`: `plugin` (`p`), `marketplace` (`m`), `skills` (`s`), `user-system-prompt` (`usp`, `-c`) export to OpenAI Codex
- `codex` render surface: 6 Codex tool variants (`Codex:shell`, `Codex:apply_patch`, `Codex:update_plan`, `Codex:request_user_input`, `Codex:web_search`, `Codex:view_image`) & `[for Codex]` identity sidecar
- `build-github-marketplace OUTPUT`: 1 marketplace repo root, `REPO-marketplace`, added by URL from Claude & Codex; writes only `.claude-plugin/`, `.agents/`, `plugins/`
- `build-github-release-assets` writes one-click VS Code installers w/o Kaye Engine inside: `REPO-VERSION-claude-vsc-installer-Win.zip` (click `install.cmd`) & `REPO-VERSION-claude-vsc-installer-linux.run` (`bash NAME.run`)
- `setup_codex_cli(chat, merged_coder)`, `set_repo_name`, `set_repo_version`, `set_default_consumer` exported from `kaye_engine`; repo name, version & default consumer name the release assets
- `PluginPlatform` (`kaye_engine.cli.plugin_platform`): 1 Strategy per plugin platform over shared template exporters
- VS Code payload API: `generate_vs_code_payload` (stage 1) writes `CLAUDE.md` & marketplace into any folder, `place_vs_code_payload` (stage 2) merges it into a Claude folder
- `get_release_asset_name`, `get_release_asset_stem` build asset names; `export_plugin_as_zip` takes optional `zip_stem` callable
- `live_run` (`kaye_engine.cli.dry_run`): run a block live inside a dry run
- `docs/installer-algorithm-doc.md`: 1 spec for both installers & `claude vs-code-extension`

### Changed

- `build-github-release` → `build-github-release-assets`, pairing w/ `build-github-marketplace`
- `sync-open-webui-skills` alias `o` → `w`; `o` now means `codex`
- `package_meta` & plugin consumer selection move from `kaye_engine.cli.claude` → `kaye_engine.cli.plugin_platform`
- release assets named `REPO-VERSION-TYPE[-CONSUMER|-OS].ext`; default consumer's name omitted
- `claude plugin` positional `CONSUMER_PROJ` → `CONSUMER`, after `FOLDER`; unknown name exits 1 listing valid ones
- `claude vs-code-extension` registers marketplace (`extraKnownMarketplaces`) & enables its plugins (`enabledPlugins`) in `settings.json`; manual add-marketplace step gone
- Claude Desktop & VS Code install walkthroughs, w/ screenshots, move to `kaye-library`'s `docs/claude-usage-doc.md`; `docs/claude-doc.md` keeps command reference

> [!WARNING]
> Breaking: `build-github-release` & `sync-open-webui-skills` alias `o` gone, no fallback; release workflows call `build-github-release-assets`, Open WebUI syncs via `w`

> [!WARNING]
> `build-github-release-assets` takes 1 required `OUTPUT` only: `-o`/`--output`, consumer arg & `dist/` default gone; consumer projects must call `set_repo_name`, `set_repo_version`, `set_default_consumer` first. `claude plugin` w/o consumer exports default consumer only, not every consumer (`claude plugin -z . NAME` unchanged)

> [!WARNING]
> `claude vs-code-extension` backs up differing `CLAUDE.md` to `CLAUDE.md.YYYYMMDDHHMMSS.bak` before replacing it & edits `settings.json` on every run (missing keys only; invalid JSON aborts, nothing written)













## 2026-11-13: Minor Release [11.1.0]

### Added

- `blueprint show` and `blueprint preview` take `-C/--no-color`
- list modes of `blueprint`, `glossary`, `exportable`, `dynamic-substitution`, `dynamic-node` take `-r`, `-N`, `-f table|tsv|json`, `-C`; `json` is an array of names
- `-v`/`-q`/`-V`/`-Q` on `affordance`, `variant`, `render-profile`, `blueprint list`
- `docs/consumer-doc.md`: starting point for building a consumer on the engine or `kaye-library`
- `register_abbr_glossary` takes keyword-only `description` and `when_to_use` for the glossary skill

### Changed

- short letters `variant -F`, `variant -a`, `claude plugin -N`, `export-json -f` are long-only; one letter now means one flag across the CLI
- `--comment`/`--no-comment` lose `-c`/`-C` everywhere; `-C` always means `--no-color`
- `blueprint show` field flags become one `-F/--field FIELD`; `blueprint preview` options are long-only
- `affordance`, `variant`, `render-profile` column `remark` is now `description`; default columns are the counts `variant_count`/`sidecar_count`, lists `variants`/`sidecars` are opt-in via `-c`; headers are lowercase in every format
- list output sorted within `dynamic-node` runs, `render-profile` variant and sidecar lists; counts read `label (N)`
- `blueprint show` summary follows the list rules: table on a TTY, `key<TAB>value` piped, object with `-f json`
- unknown names on `glossary`, `exportable`, `dynamic-substitution`, `dynamic-node`, `blueprint` give one `ERROR unknown <command>: <name>` line with a `did you mean` hint, exit 1
- `blueprint validate` prints one check-mark line on a TTY, nothing piped; an empty `-r` match logs `no <things> match <pattern>`
- list commands exit 1 naming the flag when a render flag meets list mode or a list flag meets an entry
- informational commands print a colored banner on a TTY; piped, tsv, json output stays plain
- bundled Claude variant remarks list their tools
- plugin and marketplace keywords come from the consumer's `keywords`, else `prompt-engineering` and `agent`, plus the plugin name; `persona` dropped
- `skill` and `claude skills` stamp each skill with its owning consumer's version; `export_skills_as_folders`, `export_skills_as_zips` default `version` per entry
- `kamilog` pins to `v3.0.0`
- README gains install and Contributing sections; `docs/claude-doc.md` rewritten for users with Claude Desktop and VS Code walkthroughs; docs point to live list commands

> [!WARNING]
> CLI flags changed: long-only `variant --flat`, `variant --affordance`, `claude plugin --no-version`, `export-json --output-file`; `--comment`/`--no-comment` lose `-c`/`-C`; `blueprint show` uses `-F/--field`; `description` replaces the `remark` column; `affordance` and `render-profile` default columns changed. Update scripts before upgrading

### Removed

- `docs/github-release-doc.md`
- unused `flask` dependency

### Fixed

- `claude code --help` shows `surface=claude`
- docs no longer claim `claude vs-code-extension` writes `settings.json` permissions; related docs match the live commands
- `register_cli_main_parser` no longer crashes on an uninstalled consumer distribution; `--version` reads `unknown (not installed)`
- `docs/consumer-doc.md` examples corrected
- `build-github-release` logs the real zip name, `NAME-claude-VERSION.zip`













## 2026-11-07: Patch Release [11.0.1]

### Changed

- plugin zips named `NAME-claude-VERSION.zip` (`NAME-claude.zip` with `-N`)
- root logger renamed `kaye.engine` → `kaye-engine`; child loggers follow

> [!WARNING]
> Log filters or handlers keyed on `kaye.engine*` stop matching; update them to `kaye-engine*`

### Fixed

- `-v`, `-q`, `-V`, `-Q` now apply to every engine logger, not only the running command's own













## 2026-11-06: Major Release [11.0.0]

### Added

- `build-github-release` subcommand: write a consumer's versioned plugin `.zip` for a GitHub Release
- `claude plugin` takes an optional `CONSUMER_PROJ` to export one consumer's plugin; `export_plugins_as_folders`, `export_plugins_as_zips` take `consumer_name`
- `render-profile` (`rp`) subcommand lists registered render profiles
- shared list flags on `affordance`, `variant`, `render-profile`: regex filter, columns, long cards, names only, table/tsv/json, no color
- `register_affordance()` and `register_render_profile()`; affordances, variants, profiles carry a `remark`
- 5 built-in render profiles: `claude`, `claude-vsc`, `continue`, `hermes`, `comfy`
- built-in affordances (59) and variants (131) with remarks, covering every Claude tool family and 47 `Hermes:` tools
- native `new`, `owr`, `mv`, `del` badges on file deed lines; `create_zip` deed, `quiet_deeds()`

### Changed

- Claude affordance variants take one `Claude:` prefix; Chat and Cowork twins merge
- text exports leave an identical file alone and report it `unchanged` (`-vv`); `--dry-run` agrees
- `hermes` defaults to the `hermes` surface, renders `Fallback` sidecars and `QwenImage`, and fills every profile in one pass
- `Skill.write`, `export_skills_as_folders` accept 1 or many destination folders
- `--surface` choices come from the render profile registry on every rendering command
- bare `blueprint`, `exportable`, `dynamic-node`, `glossary`, `dynamic-substitution` default to `ls`
- zip exports print 1 summary line by default and hide temp-dir paths; `export_plugins_as_zips`, `export_skills_as_zips` return the zip count
- `affordance`, `variant` print aligned tables on a terminal, tsv when piped, and log 1 `NOTE` on an empty registry

> [!WARNING]
> `register_variant()` raises `KeyError` for an unregistered affordance: call `register_affordance()` first. `affordance`, `variant`, `render-profile` take flags only; the old column and info flags are gone, `-r` and `-a` now take a regex, and `variant` on a terminal groups by affordance (`-F` for flat).

> [!WARNING]
> Render profiles `chat`, `cowork`, `code`, `vsc`, `ioschat` are replaced by `claude` and `claude-vsc`; `ClaudeChat:*`, `ClaudeCode:*`, `ClaudeCowork:*`, `ClaudeiOSChat:*` variants and identity markers become `Claude:*`. Rename corpus sidecar references, or they stop matching.

### Removed

- `export-image-prompt` (`img`) subcommand; the image-prompt registry stays but no engine command reads it
- `setup_claude_cli(affordance_groups=, surface_profiles=)`, `register_claude_affordances()`, `get_surface_profiles()`: register through `register_variant()` and `register_render_profile()`
- unused `verbose` argument of `export_skills_as_zips`

### Fixed

- `hermes` fills every named profile with the same skills as the default one
- `SKILL.md` and Continue rule write lines respect `-v`/`-q`













## 2026-10-19: Major Release [10.0.0]

### Added

- `claude plugin` writes one plugin per registered consumer holding exportables (`-z`: one `.zip` each); `claude marketplace` always carries the name `kaye-engine` and lists one plugin per consumer; `hermes` writes `skills/<consumer>/` per consumer
- every consumer registers its own record via `register_consumer` (a repeated canonical name raises), `set_entry_consumer` names the one owning the process-wide CLI identity, and `get_consumer`, `iter_consumers` serve per-consumer export
- every exportable names its owning consumer at registration (`consumer=`), with no fallback; a `glossary-*` abbr group takes its glossary's consumer, and `set_abbr_group_consumer` claims the remaining abbr groups
- `override_exportable(name, blueprint, *, consumer, render_profile=None, always_apply=None)` lets one consumer replace another's exportable: it validates the blueprint (unknown names, cycles), sets blueprint and render profile together, and moves the skill to the overriding consumer's plugin
- `setup_claude_cli` chat and coder names, and `setup_hermes_cli` soul name, are optional; a subcommand needing an unset one exits 1 with a clear message
- `register_corpus_under_node(node_path, source)` records a corpus source under a node of the tree, the root (`()`) included; several consumers may contribute to one tree, in any order
- `register_cli_main_parser(package_name, program_name)` lets a consumer console script build on the engine parser: one shared `--help` text, its own usage line and `--version`
- `KAYE_ENGINE_DISPLAY_NAME` names the engine once, for the CLI description and the generated-by comment line
- marketplace manifest carries the engine version
- docs: `override_exportable`, `consumer=` on registrations, abbr layering, and abbr group ownership documented in `exportable-registry-doc.md`, `prompt-doc.md` and `abbrs-doc.md`

### Changed

- `load_corpus_tree` drops line-anchored markdown comments (`<!-- ... -->`, single or multi-line) from the corpus, so authoring notes never render; fenced code blocks and tag blocks keep theirs, and the generated blueprint-info comment is unaffected
- `compute_fenced_line_mask` also marks markdown tag blocks (`<name>` to `</name>`), so sparseness, heading split, and load-time blank-line collapse leave them untouched like fenced code blocks
- `register_dynamic_substitution` raises `ValueError` on a duplicate name instead of overwriting
- `populate_abbr_data_with_json_file` layers: a later file may repeat an (abbreviation, meaning) pair to add tags, glossaries or a missing remark; `priority` and `wrap` must match, a conflicting remark raises
- CLI description reworded: compile a Markdown prompt corpus into agent skills; package description rewritten

> [!WARNING]
> The marketplace written by `claude marketplace` and `claude vs-code-extension` is renamed from the consumer's name to `kaye-engine`, and the plugin export is now per consumer; no migration code ships. Uninstall the marketplace previously named after your consumer, install the new `kaye-engine` marketplace, and remove the stale `@<old marketplace>` keys from `enabledPlugins` in your Claude settings by hand.

> [!WARNING]
> `register_consumer` is additive and raises on a repeated canonical name; the `get_consumer_*` getters read the entry consumer set by `set_entry_consumer`; `register_blueprint` and exportable `register_abbr_glossary` require a registered `consumer`; `get_plugin_name` is removed; `export_hermes_folder` takes no `version`.

> [!WARNING]
> `load_corpus_tree()` takes no argument and builds the tree from the registrations, parsing each source on its own; a source's top headings must sit one level below its target, and a duplicate sibling heading raises. Migrate `load_corpus_tree([a, b])` to `register_corpus_under_node((), a)`, `register_corpus_under_node((), b)`, then `load_corpus_tree()`; a source that relied on concatenation to nest under the previous file registers under that node instead.

### Fixed

- `claude code` exports every consumer's plugin, not the entry consumer's alone
- `claude plugin` and the other `claude` exports exit 1 w/ clear message when no consumer is registered
- abbr groups no longer registered while the loaded abbr data is still empty













## 2026-10-06: Minor Beta Release [9.1.0-beta]

### Added

- `hermes` subcommand (`m`): writes a Hermes home from a required `FOLDER`: root `SOUL.md`, `profiles/<name>/SOUL.md`, and every exportable as an Agent Skill; `setup_hermes_cli(soul_blueprint_name, profile_blueprint_names)` names the souls, an unknown name exits 1
- `register_consumer(display_name, canonical_name, version)` and getters `get_consumer_display_name()`, `get_consumer_canonical_name()`, `get_consumer_version()`; the canonical name is the plugin, marketplace, marketplace folder, and Hermes skill folder name
- `claude skills` (`claude s`): every exportable as Agent Skills into `~/.claude/skills`; `-z` makes one `.zip` per skill
- `skill NAME... FOLDER` and `skill --all`/`-a FOLDER`: export named Agent Skills into a required FOLDER; an unknown name aborts before anything is written
- `kaye_engine.skill`: agent-neutral package holding `Skill`, the folder and `.zip` writers, and `select_exportables`
- `-n`/`--dry-run` on `skill`, `continue`, `export-image-prompt`, `export-json`, and `claude plugin`/`marketplace`/`code`/`vs-code-extension`: reports every file, directory, and archive step with the `dry` badge, writes nothing; `sync-open-webui-skills` lines carry the same badge
- `Blueprint`: frozen, hashable, picklable value selecting nodes by path, built and shipped without a corpus; edited by pure functions (`create_blueprint`, `create_blueprint_from_node`, `checkmark_nodes`, `uncheckmark_nodes`, `merge_blueprints`, `replace_meta`, `parse_blueprint_tree`, ~~)
- `BlueprintMeta` for descriptors and `display_name`, read via `show_description()`, `show_when_to_use()`, `show_globs()`, `show_display_name()`
- JSON blueprint form: `encode_blueprint`, `decode_blueprint`, `parse_blueprint_json`, `dump_blueprint`, `save_blueprint`, `load_blueprint`
- `CorpusIndex` and `BlueprintSelection`: one index per process, selections bound as bitmasks; `clear_corpus_tree()` and `add_corpus_clear_hook()`
- late-bound `str` dependencies, validated at `register_blueprint()`
- `validate_blueprint`, `resolve_dependencies`, `trace_dependencies`, `diff_blueprints`, `show_blueprint`, `show_dependencies`, `BlueprintRegistry.resolve_profile()`
- `blueprint validate` (`v`), `preview` (`p`), `render` (`r`) take `-D`/`--no-dependencies`; `blueprint show` (`s`) prints a summary or one field with `-d`, `-w`, `-g`, `-p`, `-n`
- `BLUEPRINT` argument of every blueprint command reads stdin as preview tree or JSON
- `--help` of every subcommand links its GitHub doc

### Changed

- `kamilog` 3.0 compatibility: file and directory actions log through `kaye_engine.deed`, same wording as before; run-mode badges use `set_persistent_badges()`
- `kamilog` is a package dependency, not a vendored copy
- registering about 160 blueprints no longer deep-copies the corpus per blueprint: `kaye --version` drops from 1.375 s to 0.142 s, rendered output is byte-identical
- rendering walks a selection bitmask; `parse_blueprint_tree` selects only `[x]` lines; `merge_blueprints` is a set union, `left` winning meta
- `blueprint ls` → `blueprint list` (`ls` kept as alias); `blueprint show` is now the summary, the preview tree moved to `blueprint preview`
- `blueprint render` of a registered name keeps its registry render profile
- blueprint errors report as one critical log line and exit code 1
- `skill` no longer exports everything by default; `claude skills` does
- `Skill` and its writers moved from `kaye_engine.cli.skill` to `kaye_engine.skill`
- `claude plugin --no-version` short flag `-n` → `-N`
- docs: CLI guides merged into the main docs; `docs/sidecar-doc.md` replaces the affordance and sidecar docs

> [!WARNING]
> Blueprint API reworked; migrate before upgrading:
>
> | Before | Now |
> | --- | --- |
> | `PromptBlueprint` (a `dict` subclass) | frozen `Blueprint` plus pure functions |
> | `bp.checkmark(n)`, `bp += n` | `bp = checkmark_nodes(bp, n)` |
> | `bp.uncheckmark(n)`, `bp -= n` | `bp = uncheckmark_nodes(bp, n)` |
> | `bp.merge(o)`, `bp \| o` | `merge_blueprints(bp, o)` |
> | `bp.prune()` | removed |
> | `PromptBlueprint.parse(t, corpus_tree=)` | `parse_blueprint_tree(t)` |
> | `create_full_blueprint()`, `create_empty_blueprint()`, `create_from_node()` | `create_blueprint(is_full=)`, `create_blueprint_from_node()` |
> | `bp.render_prompt()` and the other render methods | `render_prompt(bp)` and the other render functions |
> | `bp.sidecars`, `BlueprintDescriptorSidecars` | `bp.meta`, `BlueprintMeta`, `show_description()` and friends |
> | `load_corpus_tree(name, sources, is_default_tree=)`, `get_corpus_tree(name)`, `get_default_corpus_tree()` | `load_corpus_tree(sources)`, `get_corpus_tree()` |
>
> A node can no longer be given as a hash integer, a registered blueprint's `.blueprint` must be reassigned rather than mutated, and a second `load_corpus_tree()` call raises `ValueError`.

> [!WARNING]
> Blueprint CLI and API names changed; migrate before upgrading:
>
> | Before | Now |
> | --- | --- |
> | `kaye-engine blueprint show` (a preview) | `kaye-engine blueprint preview` (`p`) |
> | `kaye-engine blueprint generate` (`gen`, `g`) | `kaye-engine blueprint render` (`r`) |
> | `render_blueprint`, `render_blueprint_without_dependencies` | `preview_blueprint`, `preview_blueprint_without_dependencies` |
> | `render_blueprint_tree` | `preview_selection` |
> | `render_description`, `render_when_to_use`, `render_description_and_when_to_use` | `show_description`, `show_when_to_use`, `show_description_and_when_to_use` |
> | `extract_globs` | `show_globs` |
> | `parse_blueprint_text` | `parse_blueprint_tree` |
> | `decode_blueprint(text)` | `parse_blueprint_json(text)`; `decode_blueprint` takes a dict only |
>
> `blueprint show` now prints a summary, so a script still calling it gets different output, not an error.

> [!WARNING]
> `register_blueprint(canonical_name, display_name, blueprint)` is now `register_blueprint(canonical_name, blueprint, *, display_name="")`; move a positional name into the blueprint meta (`replace_meta(bp, display_name=...)`) or pass `display_name=`.

> [!WARNING]
> `setup_claude_cli(...)` no longer accepts `plugin_name`, `display_name`, `marketplace_name`, `version`, or `marketplace_folder_name`; call `register_consumer(...)` instead. `get_claude_cli_consumer_version()` and `get_claude_cli_display_name()` are replaced by `get_consumer_version()` and `get_consumer_display_name()`. `setup_hermes_cli(...)` no longer accepts `skill_category`, and `get_hermes_skill_category()` is removed.

> [!WARNING]
> `kaye-engine claude plugin -n` now means `--dry-run`; use `-N` for `--no-version`. `kaye-engine skill FOLDER` no longer exports everything; use `claude skills` or `skill --all FOLDER`. `export_skills_as_zips` now requires a `version` argument.

### Removed

- `blueprint generate` (`gen`, `g`) and the old blueprint API names, with no alias
- `PromptBlueprint`, `.prune()`, the `|`, `+=`, `-=` operators, hash-integer node arguments, `BlueprintDescriptorSidecars`, `.sidecars`, `node_resolver.py`
- `tree_name`, `is_default_tree`, `get_default_corpus_tree`, and the name-keyed tree cache
- vendored `kaye_engine/kamilog.py`; `from kaye_engine import kamilog` no longer works
- `(dry run)` suffix on `sync-open-webui-skills` lines, replaced by the `dry` badge
- `docs/cli/` guides, folded into the main docs













## 2026-09-27: Major Release [9.0.0]

### Added

- `sync-open-webui-skills` CLI (alias `o`): sync every exportable into a
  running Open WebUI server as an Agent Skill, creating, updating, and
  (with `--prune`) removing to match; configure via `--base-url`,
  `--api-key`/`OWU_API_KEY`, preview with `--dry-run`
- `continue` CLI (alias `c`): export every exportable into a Continue
  folder as a rule or an invokable prompt
- `always_apply` export-policy flag: marks an entry unconditionally
  relevant; `continue` exports it as an always-apply rule, the Agent
  Skill exporter ignores it
- `register_comment_line()`: appends a project's own line to the
  generated prompt comment
- task-oriented CLI guides under `docs/cli/` for `claude`, `continue`,
  `export-json`, and `sync-open-webui-skills`

### Changed

- generated prompt comment is now a multi-line block, one line per fact,
  joining into one line only at `sparseness=-1`
- `export-image-prompt`'s `-AVOID` files drop the `Name:` title line,
  keeping only `{avoid}` content
- CLI subcommands renamed: `comfy-ui-export` (`y`) → `export-image-prompt`
  (`img`), `exportable-as-json` (`j`) → `export-json` (`json`),
  `upsert-open-webui-skills` → `sync-open-webui-skills` (alias `o`
  kept), `list-affordance` (`lsa`) → `affordance` (`afd`),
  `list-variant` (`lsv`) → `variant` (`var`)
- `register_comfy_ui_exportable()`/`comfy_ui_exportable_registry` renamed
  to `register_image_prompt_exportable()`/`image_prompt_exportable_registry`;
  the image-prompt export no longer names ComfyUI anywhere
- `claude skill` (`claude s`) moves up to the top-level `skill` (`s`)
  command; its output is now called Agent Skills, an open standard,
  rather than Claude skills

> [!WARNING]
> The old subcommand names and aliases are removed outright, with no
> deprecated shims: `comfy-ui-export`/`y` → `export-image-prompt`/`img`,
> `exportable-as-json`/`j` → `export-json`/`json`,
> `upsert-open-webui-skills` → `sync-open-webui-skills`,
> `list-affordance`/`lsa` → `affordance`/`afd`,
> `list-variant`/`lsv` → `variant`/`var`. Update any script that calls them.

> [!WARNING]
> `kaye-engine claude skill`/`claude s` no longer exist; use
> `kaye-engine skill`/`s`. The Python modules moved from
> `kaye_engine.cli.claude.skill` to `kaye_engine.cli.skill`.

> [!WARNING]
> `comfy_ui_exportable_registry` and `register_comfy_ui_exportable()` no
> longer exist; use `image_prompt_exportable_registry` and
> `register_image_prompt_exportable()`.

### Fixed

- generated prompt comment could be missing its `blueprint: NAME` line
  (`exportable`, skill export, ~)
- negative-prompt image rendering no longer prints stray title lines,
  only `{avoid}` content













## 2026-09-17: Minor Release [8.1.0]

### Added

- `RenderMode` flag enum (`NORMAL`, `NEGATIVE`, `POST_ORDER`,
  `REVERSE_ORDER`, `IMAGE`) and `RenderProfile.mode`, unifying negative-prompt,
  post-order, reverse-sibling, and flattened-heading rendering behind one
  entry point on `PromptBlueprint` and `BlueprintRegistry`; `--reverse-order`
  exposes the new sibling-reversal mode on the shared render-option CLI
  parser
- `Exportable.supports_negative_content`, the capability flag marking which
  exportable kinds can render a negative prompt
- `register_comfy_ui_exportable()`/`comfy_ui_exportable_registry`, opting
  already-registered exportables into a ComfyUI export subset
- `comfy-ui-export` (alias `y`) CLI subcommand: writes the ComfyUI subset to
  `FOLDER` as one Markdown file per entry, plus an `-AVOID` sibling wherever
  negative-prompt content exists
- `exportable-as-json` (alias `j`) CLI subcommand: exports the full
  exportable registry as flat JSON
- `Affordance.usage_sidecar_name`/`Variant.lack_sidecar_name`, reinstating
  per-variant absence tracking (removed in `7.4.0`) alongside the
  affordance-level presence/fallback sidecars

### Changed

- exported-glossary canonical-name prefix shortened `abbr-glossary-` →
  `glossary-`

- `exportable-as-json`'s default export now folds `{avoid}` content inline,
  same flat-string shape as before
- affordance/variant mechanism documentation split out of
  `sidecar-node-doc.md` into its own `docs/affordance-doc.md`
- render internals split from a single `render.py` into a `render/`
  subpackage by concern; every call site keeps working unchanged

> [!WARNING]
> Renames every exported glossary's canonical name; any consumer
> referencing the old `abbr-glossary-*` form must update to `glossary-*`

### Fixed

- negative-prompt rendering (`RenderMode.NEGATIVE`/`POST_ORDER`) no longer
  skips a checkmarked node's `{avoid}` content under an unchecked ancestor,
  and no longer prints a bare, contentless heading for an ancestor with no
  `{avoid}` content of its own
- `exportable-as-json`/`comfy-ui-export` now emit progress logging at
  `-vvvv`, matching every other CLI subcommand













## 2026-09-02: Major Release [8.0.0]

### Added

- `dependencies` field on `PromptBlueprint`: declares other blueprints it directly depends on, resolved recursively and merged as a checkmark union (diamond-safe, cycle-guarded) by new `render_prompt()`/`render_blueprint()`; an entry may be a `PromptBlueprint` or a registered blueprint's canonical name (`str`)

### Changed

- `PromptBlueprint.generate_prompt()`/`generate_blueprint()` renamed `generate_prompt_without_dependencies()`/`generate_blueprint_without_dependencies()`; new `render_prompt()`/`render_blueprint()` are the dependency-aware replacements for final, LLM-facing output — every registered, exported blueprint's content is dependency-aware by default
- `BlueprintRegistry.merge()` removed; compose blueprints via `dependencies=[...]` instead
- `setup_claude_cli(...)`'s `chat_coder_exportable_name` parameter (and its matching attribute/getter) renamed `merged_coder_exportable_name`, since a consumer's merged Coder exportable need not be named "chat-coder"
- `load_corpus_tree()`'s second parameter renamed `file_path` → `sources`, now an ordered `list[str or Path]` concatenated into one logical document before parsing

> [!WARNING]
> `PromptBlueprint.generate_prompt()`/`generate_blueprint()` no longer exist; for the old, dependency-blind own-content-only output use `generate_prompt_without_dependencies()`/`generate_blueprint_without_dependencies()`, or switch to the new dependency-aware `render_prompt()`/`render_blueprint()`.

> [!WARNING]
> `BlueprintRegistry.merge()` no longer exists; use `dependencies=[...]` on `PromptBlueprint`.

> [!WARNING]
> `setup_claude_cli(...)`'s `chat_coder_exportable_name` parameter is renamed `merged_coder_exportable_name`; `_chat_coder_exportable_name` and `get_claude_chat_coder_exportable()` are renamed `_merged_coder_exportable_name` and `get_claude_merged_coder_exportable()`.

> [!WARNING]
> `load_corpus_tree()` no longer accepts a single `file_path`; pass a `sources` list instead, e.g. `[Path("path/to/corpus.md")]`.













## 2026-08-29: Minor Release [7.5.0]

### Added

- `is_term_definition_forced` option on `register_abbr_glossary` and
  `GlossaryNode` rendering, forcing every entry in a glossary to render
  as a term definition regardless of its own `term_definition` tag

### Changed

- `term_definition`-tagged abbr entries no longer match
  `(decode-only-abbr)` query scans

### Fixed

- corpus load-time blank-line collapsing now skips fenced code blocks,
  so blank lines inside a fence survive verbatim instead of being
  compressed regardless of render-time `sparseness`













## 2026-08-24: Minor Release [7.4.0]

### Added

- `Affordance`/`Variant` two-level capability model, replacing the
  single-level affordance, with a `Fallback` sidecar checkmarked when
  every variant under an affordance is absent
- `list-variant`/`lsv` CLI subcommand, listing registered variant names
- `DynamicSubstitution` registry: a lighter-weight `(((name)))`
  substitution path alongside the tree/glossary mechanism, with a new
  `dynamic-substitution`/`ds` CLI subcommand
- opt-in flag on `register_abbr_glossary` gating whether a glossary is
  reachable as a dynamic substitution

### Changed

- prompt rendering now applies dynamic substitutions before
  re-applying blank-line sparseness, so a substituted value can no
  longer be split apart by trimming that ran before it existed
- `RenderProfile.affordances`/`merge_affordances` renamed to
  `variants`/`merge_variants`; `--affordance`/`-a` CLI flag renamed
  `--variant` (long-flag only); `setup_claude_cli`'s
  `affordance_names` parameter renamed `affordance_groups`; the
  `affordance` CLI subcommand renamed `list-affordance`/`lsa` and now
  lists affordance names only

> [!WARNING]
> `--affordance`/`-a` and `RenderProfile.affordances` no longer exist;
> use `--variant` and `RenderProfile.variants`. The `affordance` CLI
> subcommand now lists affordances only — use `list-variant` for
> variant names.

### Removed

- per-variant `Lack` sidecar, superseded by the affordance-level
  `Fallback` sidecar

### Fixed

- `register_abbr_glossary`'s `user_invokable` kwarg now actually
  controls its exportable group's `user_invokable` flag, instead of
  every glossary group hardcoding it `True`
- corpus/markdown parsing (heading detection and blank-line
  sparseness) now ignores lines inside fenced code blocks, so
  heading-shaped or blank lines fenced in a code sample no longer get
  misparsed or stripped













## 2026-08-21: Minor Release [7.3.0]

### Added

- `--version` flag on the `kaye-engine` CLI
- `affordance` registry and CLI subcommand, tracking platform
  capabilities a rendered prompt can check for
- `glossary`/`g` CLI subcommand, printing or listing a registered
  glossary
- shared `--surface`, `--comment`/`--no-comment`, `--conditional-sidecar`,
  `--affordance`, and `--sparseness` flags across every command that
  renders a prompt, via a common `RenderProfile` settings bundle
- `disable_remark` option on a glossary, omitting the `(...)` remark
  suffix from its rendered entries, overridable per render
- `term_definition`-tagged abbreviations now render as a plain
  term-definition list item instead of the usual `abbr:meaning` form

### Changed

- Claude surface and affordance configuration moved out of
  `kaye-engine`; a consumer project now supplies its own surfaces and
  affordances instead of relying on a built-in catalog
- `claude user-system-prompt` (`usp`) now prints the prompt to stdout
  instead of writing a file
- default blank-line trimming (`sparseness`) is stricter — omitting
  `--sparseness` now strips blank lines instead of keeping single ones
- every dynamic node (built-in types and registered glossaries) now
  attaches to a corpus automatically; an authored heading is only
  needed to customize its placement or preface
- `export` CLI subcommand renamed `exportable` (alias `x` kept)
- `claude`'s `anthropic` alias dropped; `a` still works
- decode-only abbreviations node renamed `decode-only-abbr`

### Fixed

- a dynamic node with an authored heading now attaches at that
  heading's exact spot in the tree, instead of always at the root
- documentation corrections: `AGENTS.md`/`CONTEXT.md` referenced
  getters that no longer exist; the abbreviation-tag reference was
  missing `term_definition`; the README was missing a link to the
  exportable-registry docs













## 2026-08-10: Minor Release [7.2.0]

### Added

- `AbbrTagNode`, a dynamic node parametrized by an `AbbrTags` member,
  accessible via `kaye-engine dn TAG_NAME`
- `sparseness` control for blank-line collapsing in rendered output, via
  `-s`/`--sparseness` on `blueprint generate` and `dynamic-node`
- free-form, consumer-defined glossary names in `abbrs.json` `tags`
- `register_abbr_glossary()`/`get_abbr_glossary()` for glossary
  registration, plus a `glossary_priority_threshold` render-time filter
- `GlossaryNode`, a dynamic node rendering a registered glossary as a
  `(glossary-name)` heading, with optional sorting and numbered-list
  output
- `dynamic-node ls` to list every available `NODE` value; `dynamic-node`
  now accepts multiple `NODE` values in one call
- `Exportable` base class and `exportable_registry`, unifying blueprints
  and abbreviation/glossary groups under one registry
- `kaye-engine export`/`x` CLI subcommand to print or list registered
  exportables

### Changed

- CLI subcommand `prompt` renamed `blueprint` (alias `bp`)
- `(Abbreviations)` dynamic node renamed `(Decode-Only Shorthand)`
- sidecar descriptor rendering now goes through the shared `sparseness`
  control
- Claude-CLI setup consolidated into a single `setup_claude_cli(...)`
  call; plugin/marketplace naming and versioning are now fully
  consumer-supplied
- the fixed abbr-tag dynamic nodes are replaced by glossary-based
  `(glossary-name)` nodes
- the `{for claude code}` sidecar is replaced by eight named
  `{Claude Tool:...}` sidecars, checkmarked per Claude export surface
- `BlueprintRegistry`/`ExportableAbbr` now register into the shared
  `exportable_registry`

### Removed

- `set_claude_plugin_marketplace_name` and related setters, superseded
  by `setup_claude_cli(...)`
- `resolve_package_version`/`package_version.py`, superseded by a
  consumer-supplied version
- fixed-tag `AbbrTags` members and their dynamic node classes,
  superseded by free-form glossaries
- `NODE_TYPE_CHOICES`, the deprecated Continue AI integration, and
  `abbrs.json`'s separate `glossaries` key
- `get_abbr_data`, `get_abbr_glossary`, `get_blueprint`, and
  `get_corpus_tree` from the top-level `kaye_engine` exports (still
  importable from their owning submodule)
- unused `ABBRS_JSON_GROUP_KEY` constant

### Fixed

- `dynamic-node` failures now log through `kaye.engine` instead of
  raising a raw traceback
- `dynamic-node NODE` reuses an authored heading's preface for every
  requested node
- `(Decode-Only Shorthand)` entries now render sorted alphabetically,
  instead of following non-deterministic `set` order
- corrected several docs left stale by the `prompt`→`blueprint` rename:
  a broken doc link, an outdated `BlueprintRegistry` example, and an
  inaccurate description of `description_and_when_to_use`'s override
  behavior













## 2026-08-05: Minor Release [7.1.0]

### Added

- `dynamic-node` CLI command, renders a single dynamic node (dates,
  abbreviations, and more) straight to stdout
- new abbreviations for step-by-step plans and code documentation fields
- `prompt generate` and `prompt show` now read from stdin
- host projects can choose which blueprints back the Claude Chat and
  Coder exports
- host projects can plug kaye-engine's CLI commands into their own
  parser

### Changed

- an empty abbreviation database no longer breaks an export, it's just
  skipped
- clearer usage examples in the `prompt generate`/`prompt show` help
  text

### Removed

- old `examples/abbrs/` demo scripts, replaced by `dynamic-node`
- file-based input/output flags on `prompt generate` and `prompt show`,
  stdin/stdout only now
- the rapid blueprint option, replaced by configurable Chat/Coder
  blueprints
- Dify Studio App storage, moved out of this repository, along with its
  documentation

### Fixed

- a single-character abbreviation could wrongly match inside a longer
  word (e.g. `a` inside "and")













## 2026-08-02: Major Release [7.0.0]

> [!WARNING]
> Drops the bundled `prompt_corpus.md` and `abbrs.json` entirely, along with the whole Flask HTTP API. A host package must now supply corpus and abbreviation content through the loader APIs, and any HTTP-API integration must migrate off this project.

### Added

- corpus registry supporting multiple named, independently loaded corpus trees
- CLI startup guard that warns when a host hasn't configured its corpus or blueprints
- distinct identity constants for package metadata and plugin naming
- structured logging and error handling across the CLI, replacing silent failures
- exported skills now embed the version they were built with
- corpus loader rejects malformed dynamic-node headings
- Kaye Commit Sense (sibling tool) gained color output and shared parser infrastructure
- a commit hook enforcing consistent versions across files

### Changed

- **kaye-engine decoupled from its bundled corpus and abbreviation data** — a host package now supplies both
- an unset plugin/marketplace name is now a hard failure rather than a silent warning
- abbreviation data reworked into a lazily built singleton
- blueprint registration consolidated onto a single dynamic registry
- CLI parser construction and per-module logging reworked for extensibility
- blueprint rendering gained a default corpus tree, simplifying most call sites
- the abbreviation load-order constraint was removed
- logging dependency upgraded, fixing duplicate log output
- documentation reorganized and repositioned around kaye-engine as a pluggable core
- scattered inline notes replaced by a tracked issue backlog
- Kaye Commit Sense split out of this repository
- triage tags re-leveled across the codebase
- project renamed kaye → kaye-engine, end to end

### Removed

- the Flask HTTP API and its dependency, entirely
- dead loader code and consolidated legacy docs
- large legacy test suites, replaced by leaner coverage

### Fixed

- a CLI parser extensibility bug
- a stale plugin-name resolution bug
- circular import ordering
- a merge-operator documentation error













## 2026-07-25: Minor Release [6.11.0]

### Added

- Sibling personas **Ria** and **Zin**, opening a multi-agent conversation mode

### Changed

- The Kaye persona rewritten from a polite helper into a composed and exacting aide, deference held as a discipline rather than a temperament
- Personality restructured: the standalone Introduction folded into **Personality-Kaye**, and Emotion Formatting renamed **Personality
  Formatting** around the Personality/Task content split
- The `{explicit}` sidecar rewritten as coherent prose in Kaye's own voice, supplementing the persona rather than replacing it
- `pydantic` moved to the `dev` extra, trimming an unused runtime dependency

### Removed

- Test fixtures left behind by the Introduction section and a blueprint entry that no longer exists

### Fixed

- `Project CONTEXT Writer` as an exportable blueprint, completing the set of README, CHANGELOG, AGENTS, and CONTEXT authoring rules
- The AGENTS and CONTEXT skills no longer point at two writer rules that exist nowhere in the corpus
- Commit Sense emits clean sigils and honors its 72-character message limit













## 2026-07-23: Patch Release [6.10.2]

### Changed

- Kaye Commit Sense Dify workflow — the Flask endpoint host is now a separate `FLASK_API_IP` variable, split from the former full-URL `FLASK_API_URL`, with the `http` protocol fixed in the request URLs

### Fixed

- `kaye claude vs-code-extension` — the command crashed on an installed package because `permission_cmds.jsonc` was never packaged; it now ships as package data
- packaged wheel — no longer bundles a stale duplicate `build/` tree, so a distribution carries only the package and its declared data files













## 2026-07-23: Patch Release [6.10.1]

### Added

- `docs/kaye_commit_sense_doc.md` — sigil reference table for Kaye
  Commit Sense's per-file change symbols

### Changed

- Kaye Commit Sense prompt rules — tighter sigil selection and
  refactor-case handling; 72-char line cap and single-line output for
  multi-file summaries

### Fixed

- `dump_yaml` — non-ASCII frontmatter values no longer escape to
  `\uXXXX`
- Kaye Commit Sense — primary-message output could span multiple
  lines; examples now enforce single-line output













## 2026-07-22: Minor Release [6.10.0]

### Added

- `Maintenance Before Compact` skill — now exported as a proper skill,
  replacing the VS Code `PreCompact` hook, which never fired in the
  extension
- `kaye` console-script entry point — run as `kaye --help`, no more
  `python -m kaye`
- `Gap Review`, `Resolve Merge Conflict`, `Plan for Step By Step` skills —
  now exported from existing prompt content, with test coverage for all
  three
- unified blueprint registry — a single source of truth for every
  blueprint's identity and export policy, replacing two separate lists
- finer export-visibility flags — control whether a prompt applies
  unconditionally, may be invoked by name, or may surface automatically,
  replacing one blunt flag
- shared frontmatter rendering — skills and Continue rules now emit sparse
  frontmatter (only non-default fields) through one common base
- canonical skill-name derivation — skill slugs are now derived directly
  from display names instead of tracked separately
- `kaye prompt` CLI subcommand (alias `p`) — list, preview, and generate
  prompts from the terminal
- `Sync Unit Test` skill — triages a failing test as stale (fix the test) or
  a real regression (stop and ask) before making any repair, and forbids
  weakening assertions or blindly accepting snapshot updates

### Changed

- `Gap Review` now marks critical gaps — every critical finding gets a
  visible marker at the failure site; the old four-tier severity ladder is
  replaced by a clearer three-tier classification
- `Triage Tags` writability clarified — only the loudest tag tier may be
  edited; the rest are read-only context
- `Gap Review`, `Resolve Merge Conflict`, `Plan for Step By Step` moved
  under the coder role, inheriting its context
- sidecar nodes generalized — conditional prompt sections are now
  identified by freeform name instead of a fixed enum, letting new ones be
  added without code changes
- personality tone rewritten — the old extreme submissive tone is replaced
  by a polite, respectful one across chat and every task role built on it
- `Plan for Step By Step` now enters plan mode before gathering context, not
  just after
- `kamilog` bumped to `v2.8.0` — new log levels and colorized triage-tag
  output
- corpus node lookup optimized — cached indexes avoid a full tree walk on
  every call
- skill and Continue rule export consolidated onto one shared code path
- `kaye prompt show` preview trimming issue flagged, not yet fixed

### Deprecated

- legacy blueprint loader — left in place but non-functional; pending
  removal

### Removed

- VS Code `PreCompact` hook generation — superseded by the
  `maintenance-before-compact` skill
- stale to-do comment resolved by the additions above
- legacy embedded-blueprint text files — superseded by the Python-defined
  registry
- old blueprint-list modules — folded into the unified registry
- redundant exportability tests — coverage moved to the registry-level and
  per-skill tests
- unused prompt-line-generation wrapper
- dead, unwired legacy CLI prompt module — superseded by `kaye/cli/prompt/`













## 2026-07-08: Minor Release [6.9.0]

### Added

- **30-hour clock** — `Date and Time Format` skill counts post-midnight
  times as hours `24`–`29` of the prior day (e.g. `07-01 26:00` = `07-02
  02:00`)
- **CHANGELOG breaking-change callout** — `Project CHANGELOG Writer` now
  calls for a `[!WARNING]` callout before a version's link to flag breaking
  changes
- **VS Code Extension settings permissions** — `permission_cmds.jsonc`
  defines `allow`/`ask`/`deny` Bash patterns (git read-only allowed;
  destructive/system/package commands ask), written into exported
  `settings.json` via `update_settings_json`
- **kamilog Comment Banner utilities** — `gen_comment_banner_centered` /
  `_left_just` / `_right_just` / `_zero`, backed by the now-public
  `AnsiRenderer`; new `comment_banner`/`cb` and `comment_banner_zero`/`cb0`
  CLI commands; bumped to `kamilog` v2.2.0
- **`(Abbreviations)` node in the Chat blueprint** — renders every
  `always_understand`-tagged entry from `abbrs.json`
- **`(Coding Terms)` node in the Coder blueprint** — new `CodingTermsNode`
  (tag `coding`), wired in via `coding_terms_blueprint`
- **`abbrs.json` `remark` field** — optional free-text remark on a meaning
  and/or an individual abbreviation, appended to the rendered list item
- **Dynamic node preface** — every dynamic node accepts a `preface`
  prepended to its rendered content; `load_prompt_corpus_tree()`
  auto-populates it from a matching static `prompt_corpus.md` section
- **Coding-term abbreviations** — `abbrs.json` gains `aCls`, `bCls`/`dCls`,
  `aux`, `oride`, `rf`, `rgs`, `UT`, `util`

### Changed

- **Packaging** — migrated to a single PEP 621 `pyproject.toml`; dev-only
  tools moved to a `dev` extra (`pip install -e ".[dev]"`)
- **CLI alias** — `claude user-system-prompt` alias renamed `u` → `usp`
- **kamilog custom log levels** — `ENTER`/`SKIP`/`SUCC` renumbered
  `11`/`12`/`15` → `15`/`16`/`17`, leaving headroom below `INFO` (20)
- **Git Command Safety Policy** — moved from `Agent Behavior` to `Continue
  Behavior` in the prompt corpus
- **CLI default handler** — simplified `_cli_main()` to an inline lambda
- **Comment Banner (CB) examples** — ruler spacing aligned to the
  two-space convention; docstring formatting TODOs clarified
- **`c/c` header tests** — split `test_description` into
  `test_description` and `test_when_to_use`
- **Meta Node renamed to Sidecar Node** — `kaye/prompt/sidecar_nodes/`
  package replaces `meta_node_type.py`/`blueprint_meta_nodes.py`;
  `MetaNodeType` → `SidecarNodeType`, `PromptBlueprint.meta` → `.sidecars`,
  `contains_meta_nodes` → `contains_sidecar_nodes`
- **`kaye/prompt/dynamic_nodes/` package** — every dynamic node type now
  lives together under one package with a `DYNAMIC_NODE_TYPES` registry
- **`AbbrTags.usable` split** — replaced by `always_understand`,
  `usable_in_brief`, and `coding`; `abbrs.json` entries re-tagged
  accordingly
- **`abbrs.json` schema** — each meaning's abbreviations now nest under a
  required `abbrs` key, making room for the meaning-level `remark` field
- **Prompt corpus parsing** — `PromptCorpusNode.parse()` replaces the old
  free-standing parser; parenthesized dynamic-node headings (e.g.
  `(Today)`) are now allowed directly in `prompt_corpus.md`, letting a
  corpus section double as a dynamic node's preface
- **`Coder Python` try/except and docstring boolean-return rules** —
  requires binding `as e` in every `try`/`except` with `from e` on re-raise;
  new **Boolean return** docstring rule for `:rtype: bool`
- **`(Coding Terms)` guardrail** — also forbids coding-term abbreviations in
  code comments/documentation, not just chat replies
- **`state/status` abbr key** — renamed to `state,status,stage`
- **Comment Banner example** — `helpers` heading renamed to `auxiliary`,
  matching the new `aux` abbreviation

### Removed

- **`setup.py`, `setup.cfg`, `requirements.txt`** — superseded by
  `pyproject.toml`

### Fixed

- **Marketplace/plugin author metadata** — `export_marketplace` and
  `export_plugin_as_folder` now parse `Author-email` correctly and build a
  proper `Project-URL` map, instead of splitting a joined string
- **`TodayNode` date line label** — rendered `"Today: <date>"`, mismatching
  its own `(Today)` heading; now renders `"Date: <date>"`













## 2026-06-28: Patch Release [6.8.3]

### Added

`{for_claude}` meta node:

- `{for_claude}` — Claude-specific instructions, auto-checkmarked on export
- `CONTAINING_META_NODES` (`FOR_CLAUDE | PREREQUISITE`) in `kaye.cli.claude`

VS Code `PreCompact` hook:

- `kaye/cli/claude/vs_code/settings.py` — writes `Maintenance Before Compact`
  as `PreCompact` hook into `settings.json`
- **`Maintenance Before Compact`** corpus section — log session changes,
  update docs before compaction
- `{for_claude}` in **Prepare for Version Release** — `AskUserQuestion` if
  version or date missing

### Changed

- **MetaNodeType** `Enum` → `IntFlag`; enables bitwise combinations
- `contains_meta_nodes` replaces `contains_prerequisite_nodes` across prompt
  and export APIs; `CONTAINING_META_NODES` wired into Claude exports
- **`kaye claude vs-code-extension`** — writes `settings.json` with `PreCompact` hook
- **kamilog** → v1.6.1; code style applied to `meta_node_type.py`

### Removed

- `compact_with_maintenance_blueprint` — replaced by `PreCompact` hook
- stale kamilog version todo from `kaye/prompt_corpus_note`













## 2026-06-27: Patch Release [6.8.2]

### Changed

- `kamilog` logging module updated to v1.5.0
- **Prepare for Version Release** prompt clarified — [Unreleased]
  section now keeps all standard subsection headings with no entries
  beneath them, rather than leaving it entirely empty
- **Comment Banner (CB)** section restructured with table-based level
  definitions, clearer usage guidelines (when/when-not-to-use), and
  improved examples for better clarity and navigability
- **`kaye claude marketplace`** command default folder now `~/.claude/kaye_marketplace`
  instead of current directory, aligning with the VS Code Extension export location













## 2026-06-26: Patch Release [6.8.1]

### Added

- additional markdown format guidance (list, math, and diagram formatting)
  now rendered in the Rapid and Chat prompts
- HTTP API docs now cover updating an existing `systemd` deployment

### Changed

- clarified the commit-sense prefix-symbol rules and reformatted the
  primary-message and prefix examples for readability
- streamlined the `systemd` deployment guide in the HTTP API docs, with
  `sudo`-prefixed commands
- simplified the commit-sense API test suite













## 2026-06-26: Minor Release [6.8.0]

### Added

- `CONTEXT.md` — new agent-context file for system knowledge split from
  `AGENTS.md`: Project Overview, Key Concepts, Prompt Corpus Structure, and
  Repository Layout
- `BlueprintMetaNodes.__or__` — merge operator for combining meta fields
  from two blueprint instances; left operand takes priority
- `tests/__init__.py` — `TESTEE_AGENT_BEHAVIOR_CONTENT`,
  `TESTEE_STYLE_GUIDE_GOOD_WRITING_CONTENT`, `TESTEE_TITLE_CASE_CONTENT`, and
  `TESTEE_BRIEFNESS_CONTENT` constants for verifying exported prompt content
- `tests/cli/a/__init__.py` — `TESTEE_CLAUDE_BEHAVIOR_CONTENT` constant
  for verifying Claude Behavior subsection presence
- test files `cli-a-u-chat_test.py`, `cli-a-u-rapid_test.py`,
  `cli-a-u-coder_test.py`, `cli-a-u-rapid_coder_test.py` for stem-specific
  user-system-prompt content validation

### Changed

- `AGENTS.md` — trimmed to agent-behavior-only content; architecture,
  corpus structure, and layout moved to `CONTEXT.md`; selective test-run
  guidance added with source-to-test path mapping table
- `kaye/cli/claude/user_prompt/export.py` — Agent Behavior and Claude
  Behavior nodes now checkmarked in all exported CLAUDE.md files (chat, rapid,
  coder variants)
- `kaye/prompt/prompt_blueprint.py` — `__or__` merge operator now includes
  meta field merging via `BlueprintMetaNodes.__or__`
- `kaye/prompt_corpus.md` — Testing Instructions moved from Project AGENTS
  Writer section to Kaye Peer Coder section; Triage Tags converged to a flat
  mono-node section; Comment Section Headings renamed to **Comment Banner
  (CB)** with formal hierarchy levels, usage rules, and formatting examples
- tests refactored — `cli-a-c-claude_md_test.py` and
  `cli-a-v-claude_md_test.py` condensed to 2 session-scoped fixture classes;
  `cli-a-u-content_test.py` split into 4 stem-specific files; 13 coder API
  test files migrated to parametrized `TESTEE_*_CONTENT` constants; 24
  hard-coded helpers removed from `__init__.py`

### Removed

- `tests/cli/a/u/cli-a-u-content_test.py` (original combined version) —
  replaced by 4 stem-specific test files
- `tests/cli/claude/` — constant moved to `tests.cli.a`

### Fixed

- test file naming in `tests/cli/a/sz/` — 35 test files renamed from
  `cli-a-s-*` to `cli-a-sz-*` to match the zip-export naming convention
- typo in `kaye/prompt_corpus.md` — `Todo` → `TODO` in comment













## 2026-06-25: Minor Release [6.7.0]

### Added

- **`kaye claude vs-code-extension`** (alias `a v`) — new subcommand that
  writes `CLAUDE.md` and exports the kaye marketplace to
  `~/.claude/kaye_marketplace/`; one-step Claude Code VS Code Extension setup
- **7 new project prompt corpus sections** under `# Projects`: `Create README`,
  `Maintain README`, `Create CHANGELOG`, `Maintain AGENTS and CONTEXT`,
  `Create Docs`, `Initialize Project`, `Compact with Maintenance`
- **`prompts_blueprints.py`** — expanded from 2 to 12 blueprints:
  `create_readme`, `maintain_readme`, `create_changelog`,
  `maintain_changelog`, `create_agents_and_context`,
  `maintain_agents_and_context`, `create_docs`, `maintain_docs`,
  `initialize_project`, `compact_with_maintenance`,
  `prepare_for_feature_landing`, `prepare_for_version_release`
- **Project CONTEXT Writer** — new corpus section for creating and maintaining
  `CONTEXT.md` and `CONTEXT.local.md`
- **test suites** — `tests/cli/a/v/` (VS Code export), `tests/cli/a/c/`
  (code), `tests/cli/a/p/` (plugin), `tests/cli/a/cz/` (plugin zip),
  `tests/cli/a/m/` (marketplace), `tests/cli/a/u/` (user-system-prompt)
  added; `tests/__init__.py` centralized `TESTEE_*` content markers shared
  across all suites

### Changed

- **`kaye claude user-system-prompt`** (`a u`) — new `-r`/`--rapid` and
  `-c`/`--coder` flags; `--help` on all `kaye claude` subcommands now shows
  an output-folder tree via `RawDescriptionHelpFormatter`
- **`kaye/cli/claude/`** — `cli_claude/` renamed to `claude/`; subpackages
  drop the `claude_` prefix (`claude_code/ → code/`, `claude_plugin/ →
  plugin/`)
- **Style Guide capitalization split** — `Style Guide Capitalization` split
  into `Style Guide Title Case` and `Style Guide Commentary Case`; both
  exported as separate skills and Continue rules
- **`chat_blueprint` / `rapid_blueprint`** — `Role` and `(Abbreviations)`
  removed from base definitions; Dify task composes them via
  `_user_scope_blueprint`
- **Prompt corpus restructured** — `## project prompts` container removed;
  sections promoted to `## ` level; `Continue Behavior` rehomed under
  `# Agent Behavior`; renamed: `Create AGENTS` → `Create AGENTS and CONTEXT`,
  `Prepare for Release` → `Prepare for Version Release`
- **Project writer corpus sections** — `Project README Writer`, `Project
  CHANGELOG Writer`, `Project AGENTS Writer` rewritten from persona style
  to guideline style; skill metadata fields updated
- **Agent Behavior** — new Git Command Safety Policy guidance added
- **Tests refactored** — all manually-numbered `test0`...`testN` methods
  replaced with `@pytest.mark.parametrize`; alias tests in `a/s/alts/` and
  `a/sz/alts/` converted to mock-based; API task tests parametrized over
  shared constants; pytest-xdist reverted to manual opt-in (serial by default)
- **README** — Claude integration section restructured with dedicated
  `Claude Desktop` and `Claude Code VS Code Extension` subsections

### Removed

- **`kaye/cli/cli_claude/`** — removed; replaced by `kaye/cli/claude/`
- **`collapse_lines_into_single_line()`** in `blueprint_meta_nodes.py` —
  replaced with `REPLACEMENT_NEWLINE_SYMBOL.join(...)`

### Fixed

- **`BasePromptNode` lineage/hash memoization** — `generate_lineage()` and
  `__hash__` now cache results; reduces redundant calls from 33M to O(1) per
  node; single export ~10s → ~4.3s; full test suite ~109s → ~49s (2.2×)













## 2026-06-18: Minor Release [6.6.0]

### Added

- `kaye claude` command suite (aliases `anthropic`, `a`) — exports blueprints
  for Anthropic Claude:

  - `plugin` (`p`) — plugin folder; `-z` builds compressed `.plugin`, `-n`
    drops version from filename
  - `skill` (`s`) — agentskills.io Skill folders; `-z` builds `.zip` packages
  - `marketplace` (`m`) — marketplace folder; `marketplace.json` at root,
    plugin under `plugins/`

- `kamilog` logging module re-introduced (`v1.4.1`); adds `SUCC` and `DONE`
  levels
- `MetaNodeType` checkers — `is_meta_node`, `is_description`, `is_when_to_use`,
  `is_globs`, `is_prerequisite`
- `ManifestPluginJson` and `MarketplaceJson` helpers — build plugin and
  marketplace JSON manifests
- `DISPLAY_NAME` constant `"Prompt Engineering Project Kaye"` — plugin
  `displayName`, separate from `PROGRAM_NAME`

### Changed

- Claude CLI split into `claude_plugin/` and `claude_skill/` subpackages
- `AGENTS.md` expanded — meta nodes, corpus structure, layout, build/test,
  conventions

Package metadata:

- `PROGRAM_NAME` lowercased to `kaye`; `DIST_NAME` removed — single
  distribution name for all `importlib.metadata` lookups
- `setup.cfg` gains author email, homepage, repository; plugin and skill
  version derive from this source

Logging:

- Claude CLI export routes through `kamilog`, not `print()`; `-v`/`-q` set
  verbosity
- output drops timestamps and bracket framing (e.g. `DONE`, not `[DONE ]`)
- `PASS` renumbered `25` → `21`; default level now `DONE`; `-q`/`-qq`/`-qqq`
  map to `WARNING`/`ERROR`/`CRITICAL`

Exports:

- skill `SKILL.md` glob patterns moved to native `paths` frontmatter for
  path-scoped activation
- corpus blueprints carry `{prerequisite}` meta nodes, auto-checkmarked with
  their parent
- marketplace plugin placed under `plugins/<name>/`

### Removed

- `BasePromptNode.is_prerequisite_node` — use `MetaNodeType.is_prerequisite()`
- `kaye skill` top-level subcommand — superseded by `kaye claude skill`
- `kaye claude update` and `kaye claude create` stubs — superseded by
  `kaye claude plugin -z`
- `kaye/cli/cli_skill/` package — relocated to `kaye/cli/cli_claude/`

### Fixed

- `plugin.json` fields (`displayName`, `author.email`, `homepage`,
  `repository`) now populated; were blank from stale dist-info and wrong
  metadata key casing
- corpus Coder Python — prohibit type hints, require `str.format()` over
  f-strings
- corpus Coder Python Docstring — module docstring first line is filename plus
  description
- corpus Prepare for Release — drop empty subsections when promoting
  *Unreleased*
- `continue` CLI — corrected verbosity init order













## 2026-06-14: Patch Release [6.5.1]

### Changed

**Prompt Corpus**:

- coder blueprint metadata expanded:

  - All coder blueprints (Bash, C, C++, C#, Unity Engine, GDScript, HTML,
    JavaScript/TypeScript, Python, Python Docstring Style, Python Testing
    Guidelines) now carry richer `{description}` text and a dedicated
    `{when_to_use}` sub-node with trigger examples

  - Unreal Engine description unchanged; no `{when_to_use}` node added

- style and project blueprint metadata refined:

  - Good Writing, Briefness Style, Capitalization: descriptions tightened and
  `{when_to_use}` guidance added with trigger phrases

  - Skill Metadata: enforce non-repeating, concise fields; usage guidance added

  - Project blueprints (Agents, Changelog, Project, Readme, Semantic Versioning):
standardized description headers and expanded usage triggers

- **Skill version metadata**: version field now always included in exported
  `SKILL.md` files; `includes_version` parameter removed from export functions
  (version stamping is no longer optional)

- **Unit tests**:

  - `s/u` and `c/c` header tests updated across all coder, proj, style, and
    others test files to assert corpus-derived `description` and `when_to_use`
    YAML values
  - `test_version()` added to all 27 skill header tests in `s/u` directory
  - VERSION_LINE_PATTERN now matches any version string (lowercase letters,
    digits, `.`, `-`) instead of hardcoded version

### Fixed

- **`skill print`**: version is now printed correctly for skills that have no
  version field across all print modes













## 2026-06-14: Minor Release [6.5.0]

### Added

- `MetadataMDFile` (`metadata_md_file.py`): a more generic version of `RuleFile`

- **`skill` CLI subcommand** with two subcommands (aliases: `s`):

  - `skill update FOLDER` (aliases: `skill u`, `s update`, `s u`) — exports all
    blueprints, prompts, and abbreviation groups as skill folders containing
    `SKILL.md` files into FOLDER
  - `skill create FOLDER` (aliases: `skill c`, `skill z`, `s c`, `s z`) —
    creates `.zip` archives of all skill folders and places them in FOLDER

- `SKILL.md` frontmatter: `user-invocable` field — abbreviation skills are
  exported with `user-invocable: false` to suppress them from slash-command
  listings

- `export_skills_as_folders`: optional `includes_version` parameter to embed
  the package version in abbreviation skill frontmatter metadata

### Changed

- split Style Guide blueprints

- **Prompt Corpus**: refactored "Coder Python Docstring Style" meta nodes
  (`{description}`, `{when_to_use}`, `{globs}`) to proper heading level 4
  nesting so they are correctly parsed as child nodes of the section

- CLI test helpers renamed for generality:

  - `split_rule_file_basic_format` → `split_frontmatter_md_file`
  - `assert_rule_file_basic_format` → `assert_frontmatter_md_file_basic_structure`
  - backward-compatibility aliases retained in `tests.cli.c.c`

- CLI test constants: removed redundant `MD_FILENAMES` and `PROMPT_FILENAMES`
  lists; callers now use `MD_FILENAME2SKILL_NAME.keys()` and
  `PROMPT_FILENAME2NAME.keys()` directly


### Fixed

- **RuleFile**: fixed blueprint rule export to use `blueprint.meta.description`
  instead of `blueprint.meta.description_and_when_to_use` — ensures only the
  description is written to the frontmatter, not both description and when_to_use













## 2026-06-10: Minor Release [6.4.0]

### Added

- `abbrs.json`: add `"single_character"` tag to all single-character abbreviations

### Changed

- `prompt_corpus.md`

  - rename Coder docs roles to Project docs for clarity
  - Continue Behavior: avoid unnecessary closing statement

- **Dify App**: update blueprint imports in `kaye_chat_task.py` for `project_changelog_blueprint`
- **Annotation Markers**: refactor comment section heading examples for improved clarity

Programmatic API:

- rewrite `abbr_rule.py` logic to allow duplicate abbreviations occurring in different files
- refactor `abbr_rule.py` with data-driven naming dictionaries (`_TAG_NAMES`, `_WRAP_NAMES`) for
- add `AbbrTags.single_character` and `AbbrTags.emoji` to tag-based rule file exports

embedded blueprints

- rename blueprint variables for better semantic alignment with corpus node structure
- add `project_semantic_versioning_blueprint` to `embedded_blueprints.py` for Semantic Versioning documentation

Continue Export: 

- update blueprint rule exports to reflect renamed project documentation blueprints
  standardized file naming following `{rule_name}.md` pattern
- optimize `_export_by_first_char()` for single-pass bucket grouping with frozensets for O(1) lookups
  instead of 28 separate list iterations
- standardize abbreviation rule file naming convention: `abbr-*.md` → `Abbr *.md` (filename matches rule name)













## 2026-06-09: Minor Release [6.3.0]

### Added

- `BasePromptNode`: new properties

  - `.is_technical_node` — check if node name matches pattern `{name}`, identifying
    technical and special nodes (e.g., dynamic nodes)
  - `.description_subnode` — retrieve child node with heading `{description}` if
    present, supporting nodes that contain description subnodes in `prompt_corpus.md`
  - `.is_description_node` — check if node name is exactly `{description}`,
    identifying whether the node itself is a description node

- `PromptBlueprint`: new classmethod and parameter

  - `.create_from_node()` — create a blueprint from a specific node, automatically
    extracting description subnode content as blueprint description for LLM task
    relevance assessment
  - `.generate_prompt()` — new `disable_first_heading` parameter to suppress
    rendering the top-level heading when embedding prompts in larger contexts

- **Continue Export**: documentation workflow blueprints and Continue export refactor

  - `prepare_for_feature_landing` — prepare feature branch for final submission;
    generates prompts to update `CHANGELOG.md` and documentation files
  - `prepare_for_release` — prepare release branch with comprehensive documentation
    updates
  - `create_readme` — create a new `README.md` tailored to the repository
  - `create_agents` — create a new `AGENTS.md` tailored to the repository
  - `maintain_docs` — maintain and update existing `README.md` and `AGENTS.md` files
  - `maintain_changelog` — update `CHANGELOG.md` with structured entries
  - move Continue export under the CLI package and keep it out of the programmatic API

- `abbrs.json`: add two abbrs of `~` and `~~`
- embedded blueprints for documentation writing:

  - `coder_readme_blueprint` (`Coder README Writer`) — format and style guidance for
    `README.md`
  - `coder_agents_blueprint` (`Coder AGENTS Writer`) — format and style guidance for
    `AGENTS.md`

- prompt_corpus.md: **README/AGENTS Writer** role with comprehensive guidance:

  - **create README/AGENTS** — structured instructions for authoring new
    documentation files
  - **maintain README/AGENTS** — guidelines for updating existing documentation
  - **Changelog Writer** — format, versioning, and entry style standards

- prompt_corpus.md: **Maintain Changelog** — explicit guidance for CHANGELOG
  updates including:

  - feature branch change identification
  - existing entry preservation and deduplication
  - recursive blueprint handling
  - changelog structure standards

- unit tests for `continue prompt` subcommand with documentation maintenance
  scenarios

### Changed

- **Continue Export module**: refactor Continue export for CLI-only use with
  relative imports

  - moved `continue_export` package under `kaye.cli` as internal CLI subcommand
    support
  - export logic now lives behind CLI commands instead of the Python API
  - relative imports adopted for improved modularity and clearer package
    boundaries
  - standardize blueprint exported rule file names

- prompt_corpus.md: better organization of prompts related to documentation
  workflows, clearly split into:

  - **README/AGENTS Writer** (style & format guidelines)
  - **Create README/AGENTS** (create new files)
  - **Maintain README/AGENTS** (update existing files)
  - **Maintain Changelog** (CHANGELOG.md updates)

- prompt_corpus.md: **Maintain Docs** prompt expanded with:

  - recursive blueprint handling for comprehensive documentation updates
  - explicit README/AGENTS edit guidance
  - content assertion rules

- Continue Export: blueprints refactored for clarity:

  - renamed `prepare_feature` to `prepare_for_release`
  - refactored rule text for consistency
  - improved changelog export with feature-specific guidance

- prompt_corpus.md: code block formatting standardized with proper indentation

### Fixed

- `PromptBlueprint.generate_prompt()`: trim leading and trailing empty lines
  before joining rendered lines
- prompt_corpus.md: **Kaye Peer Coder**: comment section headings — corrected
  wrong example of top-level heading













## 2026-06-06: Patch Release [6.2.1]

### Fixed

- `prompt_corpus.md`: Continue Prompts: Maintain Docs: fix rule name













## 2026-06-06: Minor Release [6.2.0]

### Added

- Python CLI: subcommand `continue prompt` to support exporting **Continue Prompts**

  - comprehensive unit tests for this

`prompt_corpus.md`: 

- **Continue Prompts**:

  - Maintain Changelog
  - Maintain Docs
  - Resolve Annotation Markers
  - Prepare for Release

- Coder: AGENTS.md Writer: instruction for **writing proper** `AGENTS.md`
- `AGENTS.md` for this project

### Changed

- Python CLI: subcommand `continue` moved to `continue config`

`prompt_corpus.md`

- Coder: Python: *TestingGuidelines*: more comprehensive instruction 
- Coder: Project Structure: include `AGENTS.md`
- rename section **Style Guide** (from Style)













## 2026-06-18: Minor Release [6.1.0]

### Added

`abbrs.json`:

- add `HK$`, `JP¥`, `JP`

Programmatic API: 

- `continue_export`: 

  - split into `continue_export` package from `continue_support.py`
  - `abbr_rule.py`: export rule files split by tag, wrap type (symbol, suffix, prefix), digits, letters, and other

- `abbr_collection`: 

  - split from `abbr_collection.py`
  - `AbbrEntry`: add `as_md_list_entry()`, abbreviation list item format normalized

    - update usages & unit tests to utilize this

### Changed

- `kaye continue` CLI now delegates entirely to `continue_export`

`prompt_corpus.md`:

- update instruction on *Continue Behavior*
- more comprehensive instruction on Python *Docstring Style*













## 2026-06-05: Major Release [6.0.0]

### Added

- **Continue support**: generate **Continue** rule files for `~/.continue` via the `continue_support` package and the `kaye continue` CLI command
- **Changelog Writer** role
- new `Continue Behavior` section in `prompt_corpus.md`

Dify App *Opus Tag Smith*:

- **`Shelver` mode** for books, replacing Kaye Chat's *shelver* role
- subtitle extraction, and Flask HTTP API documentation

### Changed

- **embedded blueprints are now Python modules** (in `embedded_blueprints.py`), with shared `rapid`/`chat`/coder factories and per-blueprint `display_name`/`description`
- **CLI restructured around subcommands**: the HTTP API moved to `python -m kaye http` (alias `h`)
- in `prompt_corpus.md`, lift *Kaye Peer Coder* up one level

Dify App *Opus Tag Smith*:

- split title, subtitle, and translated-title extraction

Dify App *Kaye Chat*:

- tune difficulty-to-model thresholds

### Deprecated

- `kaye.gen_prompt` blueprint loading: replaced by direct imports from `kaye.prompt.embedded_blueprints`

### Removed

- **old embedded blueprint files** (`./kaye/gen_prompt/embedded_blueprints/` and its `.kaye_blueprint` files) and `create_blueprint` wrappers
- the `prompt` CLI subcommand (disabled, pending rework)
- Kaye Chat's *shelver* role













## 2026-05-04: Minor Release [5.5.0]

### Added

- *Opus Tag Smith* Dify App













## 2026-04-14: Patch Release [5.4.1]

### Changed

Kaye Chat *Dify App*:

- always use the higher value of `current_difficulty` and `decayed_difficulty`
  to ensure prefer more intelligent LLM(s) for each round

- update *meta content* format













## 2026-04-10: Minor Release [5.4.0]

### Added

Kaye Chat *Dify App*:

- **decaying difficulty**: a sequence of difficulty is saved to create a *Exponential Moving Average* `decayed_difficulty`

- *Kaye Peer Coder* role: MonoBehaviour:
  prompt for Inspector Field Null Guard

- *Shelver* role

### Changed

- refactorize unit tests, defining and using helper functions

Kaye Chat *Dify App*:

- connect *Fail Branch* of LLMs for **fail gracefully** design
- pre-process user query for sense node (and sense node only) by truncating and keep constant amount of lines













## 2026-04-08: Minor Release [5.3.0]

### Added

`abbrs.json` & related:

- new wrap: `currency` and `unit`
- new tags: `unit_of_measure` and `currency_symbol`
- new abbrs: *b* (bit,) *B* (byte,) *d* (dimension,) & *phy* (physics)

Kaye Chat *Dify App* roles:

- Changelog Writer
- Prompt Writer
- Librarian

### Changed

`abbrs.json` & related:

- `mpl` (implement, from `mpmt`)
- update abbrs entries with new wraps & tags
- unit tests for aforementioned above
- documentation for aforementioned above

Kaye Chat *Dify App*:

- update difficulty and LLMs conversion with one more case

  - related unit test

- for *coder* role, improve sensing PLs' prompt
- turn `show_meta_content` to off by default
- refactoring `kaye_chat.py` (Flask API)
- refactoring unit tests

### Removed

Kaye Chat *Dify App* **Kaye Peer Coder**:

- support for QML and Qt

### Fixed

Kaye Chat *Dify App*:

- *coder* role should never skip sense













## 2026-04-06: Patch Release [5.2.2]

### Added

- instruction on formatting **LaTeX**
- instruction on formatting **mermaid** graph

Kaye Chat *Dify App*, Kaye Peer Coder:

- code format instruction, especially on file name
- instruction on brace style

### Changed

Kaye Chat *Dify App*:

- enable **vision** for all LLMs
- use more readable role tags with Emoji in *meta content*

Kaye Commit Sense *Dify App*:

- re-implement as a **Chatflow** such that it can utilize:
  *OpenAI Compatible Dify App* Plugin













## 2026-04-06: Patch Release [5.2.1]

### Fixed

- handle case where unknown PLC is given













## 2026-04-06: Minor Release [5.2.0]

### Added

Kaye Chat *Dify App* Roles:

- Art Tutor
- Deutschlehrer
- Tarot Reader

### Changed

- make *Prompt Writer* part of the utility prompts
- move `abbrs.json` level up, to be in the same folder as `prompt_corpus.md`

Kaye Chat *Dify App*:

- re-implement in Dify to support **merged response**
- Kaye Peer Coder Role:

  - Unity Engine:

    - instead of specific version, simplify ask Kaye to use Unity 6
    - give specific structure for writing MonoBehaviour script

  - Comment Section Heading:

    - rewrite CSH prompt to tighten usage
    - require filename as Level 0 CSH













## 2026-03-25: Minor Release [5.1.0]

### Added

Kaye Chat *Dify App*:

- *Assistant Barista* role: assisting user managing *Coffee Note*
- *Editor* & *Secretary* roles, as merging & combination of various roles
- function docstring for Dify App nodes
- utilize `AbbrNode` for creating abbreviations node  from **query**

### Changed

Kaye *Python* Package:

- prompt corpus tree singleton (from `load_prompt_corpus_tree()`) always contains all dynamic nodes under root
- remove `.identifier` property from `BasePromptNode`

  - rename function `.generate_lineage()` (from `.generate_identifier_lineage()`)

- unit tests related to above changes
- update *Kaye Python Package API documentation*

Kaye Chat *Dify App*:

- update prompt related to difficulty, using another set of *anchor points* examples that will normally yield a higher value of difficult
- update used OpenAI LLM models

Kaye Commit Sense *Dify App*:

- update used OpenAI LLM models

### Removed

Kaye Chat *Dify App*:

- remaining prompt of *Translator* role
- remaining prompt of *Enclyelopic* role
- *Message Level* section of coder role

### Fixed

Kaye Chat *Dify App*:

- for coder role, no longer skip sense node
  when only provided `difficulty_override`,
  (sense node is still required for sensing PLs)

- include Annotation Markers for coder
- Input Field `difficulty_override` defaults to `-1`













## 2026-03-06: Patch Release [5.0.1]

### Changed

*Kaye Cash Tracker* Dify App:

- add environment variable `KAYE_API_PORT` to allow using debug port during development

### Fixed

Kaye HTTP API: Kaye Cash Tracker:

- fix bug in `fill_extract_prompt.py`













## 2026-03-01: Major Release [5.0.0]

### Added

Dynamic Nodes:

- `TodayNode`
- `AbbrNode`
- `PLCNode`

Kaye Chat: Kaye Peer Coder role:

- input field `difficulty_override`
- anchor point tasks for sense prompt
- additional information for *meta content*: times for pre-sense & task

### Changed

Kaye Commit Sense:

- minor adjustment on change commit message format to utilize *Markdown*

Kaye Chat:

- merged functions of Kaye Peer Coder

### Removed

- Kaye Peer Coder
- use of `kamilog`

### Fixed

Kaye Cash Tracker:

- re-implement app using new HTTP API













## 2026-01-18: Patch Release [4.12.1]

### Changed

- unify docstring of all `.py` files of Dify App nodes

Kaye Chat:

- utilize dify LLM node's *memory* build-in function to prevent lack of context when switching LLM

Kaye Commit Sense:

- improve prompts to summarize better
- functions for disable/enable usage of markdown syntax in result

Kaye Peer Coder:

- improve prompt
- allows *prefix meta content*
- utilize *memory* build-in, v.s.













## 2026-01-16: Minor Release [4.12.0]

### Added

- Dify App **Kaye Chat**: conversation focused agent,
  dynamically change LLM based on type of conversation

- Python HTTP API:

  - unit tests for endpoints
  - `kaye_http_api.service` to enable Kaye HTTP API to be ran
  as *systemd* on Linux; & related documentations

- `PromptCorpusNode`: implement `__getitem__()` for subscriptable

### Changed

- re-implementation of `PromptBlueprint` to improve efficiency and clarity
- update Dify App *Kaye Peer Coder* structure such that it support text streaming
- complete HTTP API support for Dify App *Kaye Peer Coder*
- complete `python_api_doc.md`













## 2026-01-09: Minor Release [4.11.0]

### Added

- dify app `kaye_peer_coder`
- Kaye HTTP API to create prompts dynamically,
  and update Dify Apps to utilize the new API:

  - Kaye Cash Tracker
  - Kaye Commit Sense
  - Kaye Event Radar: non-functional in current version
  - Kaye Peer Coder: partially functional with basic static prompt

- conversation opener for Dify App Kaye Event Radar

### Changed

- use hooks-utility as Git Submodule
- add abbreviations to `prompt_corpus.md`
- start writing *Kaye Python API documentation*

### Removed

re `prompt_corpus.md`:

- rm 2D data declaration for role *Kaye Peer Coder*
- *Peer Coder* role (adapted into a dify App)













## 2025-12-08: Patch Release [4.10.2]

### Changed

- restore basic function of role: Peer Coder

dify app `kaye_cash_tracker`:

- improve push branching logic, add a fail answer node
- improve party_from and party_to extraction in prompt to prefer using given entries













## 2025-11-24: Patch Release [4.10.1]

### Changed

- role *Prompt Writer*: improvement
- dify app `kaye_cash_tracker`: use `|` for push trigger
- dify app `kaye_event_radar`: generate URLs of various websites for better interactions













## 2025-11-20: Minor Release [4.10.0]

### Added

- dify app `kaye_event_radar`, based on previous prompt-based role *Event Search*













## 2025-11-19: Patch Release [4.9.1]

### Changed

- clean up blueprints for embedded prompts

`kaye_cash_tracker` dify app:

- clarify date extraction logic
- improve remarks creation instruction
- improve party extraction, make general

`kaye_commit_sense` dify app:

- use *promote/demote* regarding AMs
- attempt to fix wordiness

Python CLI, change args:

- change to `-f` (from `-s`)
- change to `-F` (from `-f`)
- change to `--target-file` (from `--destination-file`)













## 2025-10-04: Minor Release [4.9.0]

### Added

- utility module `kamilog` version `v1.2.0`

### Changed

CLI:

- split parsing logic into multiple files under `./kaye/cli/`
- adjustments on option argument of `kaye prompt show/gen`

`gen_prompt` module:

- add functions `load_empty_prompt_blueprint`, `load_full_prompt_blueprint`
  and adjust related code
- use `.kaye_blueprint` to store all blueprint files

`kaye_cash_tracker` dify app:

- use secret environment variable to hide user accounts details
- provide common transaction parties for better info extraction

`kaye_commit_sense` dify app:

- different behavior dealing with single/multiple files commits
- dynamically generate prompts by `gen_prompt` module using script
- utilize `long_short_threshold` to decide if a file's change is large/small
- extract filename by code node, instead of LLM (unstable result)

### Removed

- functions of cli `kaye generate_vsc_continue_prompts`













## 2025-09-25: Patch Release [4.8.1]

### Added

re `prompt_corpus.md`:

- add abbr

### Changed

re `dify_studio/`:

- rename `.yml` files to not use spaces
  improve execution time
- select emojis for each app
- use only Python code node instead of Jinja2 template node













## 2025-09-17: Minor Release [4.8.0]

### Added

- new abbreviations in `prompt_corpus.md`
- Dify App: Kaye Cash Tracker
- Dify App: Kaye Commit Sense

### Changed

- abbreviations in `prompt_corpus.md`













## 2025-09-09: Patch Release [4.7.6]

### Added

`prompt_corpus.md`:

- section `Emoji`
- role `Cash Tracker` and related blueprint
- new abbreviations

----

- script `update_prompt_blueprints_structure.py`

### Changed

- update abbreviations in `prompt_corpus.md`













## 2025-08-14: Patch Release [4.7.5]

### Changed

- improve role `git commit message`













## 2025-08-14: Patch Release [4.7.4]

### Removed

- blueprint `bibliographer`
- blueprint `book_body`

### Fixed

- update blueprints `librarian` & `librarian_bibliographer` to be used as prompt during chat
- blueprint `kyc` for missing sections













## 2025-08-14: Patch Release [4.7.3]

### Added

- abbreviations related:

  - new blueprint `all_abbreviations`
  - new blueprint `understandable_abbreviations`
  - more abbrs

### Changed

- re `prompt_corpus.md`:

  - rewrite old *book buddy* and *bibliographer* into the new **Librarian** role
  - rename previously role known as *Librarian* (and zh Librarian) to **Shelver** (and Chinese Shelver)
  - improve section `Annotation Markers` to enforce the usage of the term
  - minor update of the `Introduction` section

- improve `README.md`, especially contains a link to `prompt_corpus.md`

### Fixed

- restore section `Introduction` which was accidentally deleted
- stronger tone in paragraph preceding Understandable Abbreviations, forbid agent use these abbrs













## 2025-08-12: Patch Release [4.7.2]

### Added

- section `Elements` and `Styles` for customized language styles
- section `Briefness Style`
- section `Annotation Markers` & update related blueprints

### Changed

- split the single abbreviation table into 3 sub-lists. Utilize these abbrs in various prompts
- improve role `git_commit_message` to avoid generated output being wordy













## 2025-08-11: Patch Release [4.7.1]

### Changed

- improve `Conversation Follow Up Generation`, prefix with emoji

### Fixed

- more clearly define `Title Case`
- blueprint settings of `conversation_title_generation` and `conversation_follow_up_generation`













## 2025-08-11: Minor Release [4.7.0]

### Added

- CLI command `kaye generate_vsc_continue_prompts`: generate `.yaml` prompts that could be utilized by VS Code extension *Continue*
- blueprint `abbreviation`

### Changed

- shuffle content of `Language`, `Formats`, `Standards`
- consolidate content related to *capitalization* under section `Capitalization Style`
- content of `Comment Section Headings` to be 3-level systems













## 2025-08-10: Patch Release [4.6.2]

### Added

- blueprint `rapid`













## 2025-08-08: Patch Release [4.6.1]

### Added

- test to check runtime-generated prompt against static prompts

  - & its supporting script

### Changed

- create public function `generate_preview_tree()` of `class PromptCorpusNode` to replace direct call to `__repr__()`
- re `class PromptBlueprint`:

  - create public function `generate_preview_tree()` & `generate_prompt()` to replace direct call to `__repr__()` & `__str__()`
  - improve handling of empty lines

- re-organize & simplify all tests
- add section divider in `__main__.py` for better visual clarity













## 2025-08-07: Minor Release [4.6.0]

### Added

- section `Header Separation` and related blueprint
- section `Message Level`
- section `Commentary Capitalization` (partially from content of `Commentary Language`)

### Changed

- improve and simplify role text of `Peer Coder`
- improve section `Conversation` to prevent use of `_` for bold and italics
- some example code blocks' format, for better preview rendering

### Removed

- section `Commentary Language`

### Fixed

- corpus parsing will now keep empty lines
- ensure consistent empty lines before section header













## 2025-07-30: Patch Release [4.5.2]

### Added

- `__str__()` of `class PromptBlueprint` may include comment line
- parser flag `--no-comment` for module `kaye prompt gen`

### Changed

- improve *Conversation Follow Up Generation* role in `prompt_corpus.md`, attempt to emphasize to create short-phrase and use title case

### Fixed

- update tests criteria to accommodate new features













## 2025-07-27: Patch Release [4.5.1]

### Changed

- improve *Conversation Follow Up Generation* role (in `prompt_corpus.md`) to generate answers as follow-ups













## 2025-07-27: Minor Release [4.5.0]

### Added

- **Changelog Writer** role and blueprint
- **Conversation Follow Up Generation** role and blueprint
- *Commentary Language* blueprint

### Changed

- include more sections & improve in `prompt_writer` blueprint
- minor language fix in `prompt_corpus.md`













## 2025-07-09: Release [4.4.1]
### Changed
- rename prompt blueprint `kyc` (abbr Kaye Code) from `code`
- create Commentary Language section in `prompt_corpus.md` for comment writing style
- update various tests













## 2025-06-05: Release [4.4]
### Changed
- prompt_blueprint.py: add render datetime in version
- prompt_corpus.md:
  - improve 2d data declarations section
  - reorder Peer Coder role alphabetically
  - improve Art Tutor role with image orientation, paragraph prompts













## 2025-06-03: Release [4.3.1]
### Fixed
- fix bug in `tarot_reader.txt`, prompt generation issue
### Changed
- prompt_corpus.md:
  - improve Conversation section for language consistency
  - improve Art Tutor role for better interaction













## 2025-06-03: Release [4.3]
### Changed
- prompt_corpus.md:
  - reorganize introduction, personality, emotion response format
  - Peer Coder role updates:
    - add QML coding conventions
    - refactor code comment guidelines, add HACK instruction
    - add 2d data declarations section
  - add new Art Tutor role













## 2025-06-02: Patch Release [4.2.2]
### Changed
- rename prompt role Peer Coder (from Code Assistant)
- add Qt framework support in Peer Coder role
- improve git commit message role for shorter results
- fix bibliographer typo across project













## 2025-05-31: Release [4.2.1]
### Changed
- add language switch in title generation role













## 2025-05-31: Release [4.2]
### Added
- new prompt role Tarot Reader
### Changed
- reorganize Kaye personality prompts; move "Sir" mentions to Character section













## 2025-05-24: Release [4.1]
### Changed
- prompt comments include blueprint name info
- improve CLI `kaye prompt ls` printout layout













## 2025-05-24: Patch Release [4.0.2]
### Fixed
- include non-Python files (.md) in Python package













## 2025-05: Release [4.0.1]
### Changed
- improve conversation language consistency in prompt corpus
### Fixed
- fix CLI `kaye prompt show` blueprint retrieval bug
- fix conflicting `-f` CLI flag issue













## 2025-05-13: Release [4.0]
### Added
- implement CLI for module
- add parsers for:
  - `python -m kaye`
  - `python -m kaye prompt`
  - `python -m kaye prompt ls`
  - `python -m kaye prompt show`
- implement technical blueprints in `prompt_blueprint_loader.py`













## 2025-05-09: Release [3.3]
### Changed
- refactor prompt corpus from full prompt tree in `gen_prompt`
- refactor prompt blueprint from prompt template
- rewrite docstrings for clarity
- reorganize tests
- append kaye version at end of rendered prompt













## 2025-04-18: Release [3.2]
### Changed
- merge dev branch













## 2025-03-19: Release [3.1]
### Added
- implement `PromptTemplate` and tests













## 2025-03-16: Release [3.0]
### Changed
- rewrite `gen_prompt` module using `anytree`
- remove vscode plugin-related module
- update full prompt













## 2025-01-22: Release [2.2.1]
### Added
- add prompt for C#
### Changed
- apply minor adjustments













## 2025-03-16: Release [2.2]
### Added
- add general role
### Changed
- translate CHANGELOG from rst to md format
- update `./kaye/prompt_full.md` for general role
- update DDC tag format in librarian role
- apply minor format adjustments













## 2025-03-16: Release [2.1]
### Added
- add git diff summary role
### Changed
- split git-related prompts in `prompt_full.md`
- rename commit message writer role to git commit message writer
- update other files to accommodate renaming













## 2025-03-16: Release [2.0]
### Added
- create `.gitignore` file
- add `requirement.txt`
- distribute kaye as python package with `kaye.get_prompt`, `kaye.update_vsc` submodules
- create `static_prompts` directory with `generate_static_prompts.py` script
- add initial tests













## 2025-03-16: Release [1.4]
### Added
- add secretary role
- add librarian role
### Changed
- use ISO 639-1 language codes in prompts
- apply other prompt adjustments













## 2025-03-16: Release [1.3]
### Added
- add editor role
- add encyclopedia role source citation
- add python docstring example for boolean-returning functions













## 2025-03-16: Release [1.2]
### Added
- add abbreviation list for roles
### Changed
- reorganize prompt around role concept













## 2025-03-16: Release [1.1]
### Added
- create `prompt/` directory
- add `commit_message.md` file
### Changed
- capitalize Sir reference in `system_message.md`
- rename section mission to task in `system_message.md`













## 2025-03-16: Release [1.0]
### Added
- initial prompt for Kaye with mission adapted from ChatGPT - Genie AI extension


























[unreleased]: https://github.com/kami-lel/kaye-engine/compare/v13.0.3...dev
[13.0.3]: https://github.com/kami-lel/kaye-engine/compare/v13.0.2...v13.0.3
[13.0.2]: https://github.com/kami-lel/kaye-engine/compare/v13.0.1...v13.0.2
[13.0.1]: https://github.com/kami-lel/kaye-engine/compare/v13.0.0...v13.0.1
[13.0.0]: https://github.com/kami-lel/kaye-engine/compare/v12.0.0...v13.0.0
[12.0.0]: https://github.com/kami-lel/kaye-engine/compare/v11.1.0...v12.0.0
[11.1.0]: https://github.com/kami-lel/kaye-engine/compare/v11.0.1...v11.1.0
[11.0.1]: https://github.com/kami-lel/kaye-engine/compare/v11.0.0...v11.0.1
[11.0.0]: https://github.com/kami-lel/kaye-engine/compare/v10.0.0...v11.0.0
[10.0.0]: https://github.com/kami-lel/kaye-engine/compare/v9.1.0-beta...v10.0.0
[9.1.0-beta]: https://github.com/kami-lel/kaye-engine/compare/v9.0.0...v9.1.0-beta
[9.0.0]: https://github.com/kami-lel/kaye-engine/compare/v8.1.0...v9.0.0
[8.1.0]: https://github.com/kami-lel/kaye-engine/compare/v8.0.0...v8.1.0
[8.0.0]: https://github.com/kami-lel/kaye-engine/compare/v7.5.0...v8.0.0
[7.5.0]: https://github.com/kami-lel/kaye-engine/compare/v7.4.0...v7.5.0
[7.4.0]: https://github.com/kami-lel/kaye-engine/compare/v7.3.0...v7.4.0
[7.3.0]: https://github.com/kami-lel/kaye-engine/compare/v7.2.0...v7.3.0
[7.2.0]: https://github.com/kami-lel/kaye-engine/compare/v7.1.0...v7.2.0
[7.1.0]: https://github.com/kami-lel/kaye-engine/compare/v7.0.0...v7.1.0
[7.0.0]: https://github.com/kami-lel/kaye-engine/compare/v6.11.0...v7.0.0
[6.11.0]: https://github.com/kami-lel/kaye-engine/compare/v6.10.2...v6.11.0
[6.10.2]: https://github.com/kami-lel/kaye-engine/compare/v6.10.1...v6.10.2
[6.10.1]: https://github.com/kami-lel/kaye-engine/compare/v6.10.0...v6.10.1
[6.10.0]: https://github.com/kami-lel/kaye-engine/compare/v6.9.0...v6.10.0
[6.9.0]: https://github.com/kami-lel/kaye-engine/compare/v6.8.3...v6.9.0
[6.8.3]: https://github.com/kami-lel/kaye-engine/compare/v6.8.2...v6.8.3
[6.8.2]: https://github.com/kami-lel/kaye-engine/compare/v6.8.1...v6.8.2
[6.8.1]: https://github.com/kami-lel/kaye-engine/compare/v6.8.0...v6.8.1
[6.8.0]: https://github.com/kami-lel/kaye-engine/compare/v6.7.0...v6.8.0
[6.7.0]: https://github.com/kami-lel/kaye-engine/compare/v6.6.0...v6.7.0
[6.6.0]: https://github.com/kami-lel/kaye-engine/compare/v6.5.1...v6.6.0
[6.5.1]: https://github.com/kami-lel/kaye-engine/compare/v6.5.0...v6.5.1
[6.5.0]: https://github.com/kami-lel/kaye-engine/compare/v6.4.0...v6.5.0
[6.4.0]: https://github.com/kami-lel/kaye-engine/compare/v6.3.0...v6.4.0
[6.3.0]: https://github.com/kami-lel/kaye-engine/compare/v6.2.1...v6.3.0
[6.2.1]: https://github.com/kami-lel/kaye-engine/compare/v6.2.0...v6.2.1
[6.2.0]: https://github.com/kami-lel/kaye-engine/compare/v6.1.0...v6.2.0
[6.1.0]: https://github.com/kami-lel/kaye-engine/compare/v6.0.0...v6.1.0
[6.0.0]: https://github.com/kami-lel/kaye-engine/compare/v5.5.0...v6.0.0
[5.5.0]: https://github.com/kami-lel/kaye-engine/compare/v5.4.1...v5.5.0
[5.4.1]: https://github.com/kami-lel/kaye-engine/compare/v5.4.0...v5.4.1
[5.4.0]: https://github.com/kami-lel/kaye-engine/compare/v5.3.0...v5.4.0
[5.3.0]: https://github.com/kami-lel/kaye-engine/compare/v5.2.2...v5.3.0
[5.2.2]: https://github.com/kami-lel/kaye-engine/compare/v5.2.1...v5.2.2
[5.2.1]: https://github.com/kami-lel/kaye-engine/compare/v5.2.0...v5.2.1
[5.2.0]: https://github.com/kami-lel/kaye-engine/compare/v5.1.0...v5.2.0
[5.1.0]: https://github.com/kami-lel/kaye-engine/compare/v5.0.1...v5.1.0
[5.0.1]: https://github.com/kami-lel/kaye-engine/compare/v5.0.0...v5.0.1
[5.0.0]: https://github.com/kami-lel/kaye-engine/compare/v4.12.1...v5.0.0
[4.12.1]: https://github.com/kami-lel/kaye-engine/compare/v4.12.0...v4.12.1
[4.12.0]: https://github.com/kami-lel/kaye-engine/compare/v4.11.0...v4.12.0
[4.11.0]: https://github.com/kami-lel/kaye-engine/compare/v4.10.2...v4.11.0
[4.10.2]: https://github.com/kami-lel/kaye-engine/compare/v4.10.1...v4.10.2
[4.10.1]: https://github.com/kami-lel/kaye-engine/compare/v4.10.0...v4.10.1
[4.10.0]: https://github.com/kami-lel/kaye-engine/compare/v4.9.1...v4.10.0
[4.9.1]: https://github.com/kami-lel/kaye-engine/compare/v4.9.0...v4.9.1
[4.9.0]: https://github.com/kami-lel/kaye-engine/compare/v4.8.1...v4.9.0
[4.8.1]: https://github.com/kami-lel/kaye-engine/compare/v4.8.0...v4.8.1
[4.8.0]: https://github.com/kami-lel/kaye-engine/compare/v4.7.6...v4.8.0
[4.7.6]: https://github.com/kami-lel/kaye-engine/compare/v4.7.5...v4.7.6
[4.7.5]: https://github.com/kami-lel/kaye-engine/compare/v4.7.4...v4.7.5
[4.7.4]: https://github.com/kami-lel/kaye-engine/compare/v4.7.3...v4.7.4
[4.7.3]: https://github.com/kami-lel/kaye-engine/compare/v4.7.2...v4.7.3
[4.7.2]: https://github.com/kami-lel/kaye-engine/compare/v4.7.1...v4.7.2
[4.7.1]: https://github.com/kami-lel/kaye-engine/compare/v4.7.0...v4.7.1
[4.7.0]: https://github.com/kami-lel/kaye-engine/compare/v4.6.2...v4.7.0
[4.6.2]: https://github.com/kami-lel/kaye-engine/compare/v4.6.1...v4.6.2
[4.6.1]: https://github.com/kami-lel/kaye-engine/compare/v4.6.0...v4.6.1
[4.6.0]: https://github.com/kami-lel/kaye-engine/compare/v4.5.2...v4.6.0
[4.5.2]: https://github.com/kami-lel/kaye-engine/compare/v4.5.1...v4.5.2
[4.5.1]: https://github.com/kami-lel/kaye-engine/compare/v4.5.0...v4.5.1
[4.5.0]: https://github.com/kami-lel/kaye-engine/compare/v4.4.1...v4.5.0
[4.4.1]: https://github.com/kami-lel/kaye-engine/compare/v4.4...v4.4.1
[4.4]: https://github.com/kami-lel/kaye-engine/compare/v4.3.1...v4.4
[4.3.1]: https://github.com/kami-lel/kaye-engine/compare/v4.3...v4.3.1
[4.3]: https://github.com/kami-lel/kaye-engine/compare/v4.2.2...v4.3
[4.2.2]: https://github.com/kami-lel/kaye-engine/compare/v4.2.1...v4.2.2
[4.2.1]: https://github.com/kami-lel/kaye-engine/compare/v4.2...v4.2.1
[4.2]: https://github.com/kami-lel/kaye-engine/compare/v4.1...v4.2
[4.1]: https://github.com/kami-lel/kaye-engine/compare/v4.0.2...v4.1
[4.0.2]: https://github.com/kami-lel/kaye-engine/compare/v4.0.1...v4.0.2
[4.0.1]: https://github.com/kami-lel/kaye-engine/compare/v4.0...v4.0.1
[4.0]: https://github.com/kami-lel/kaye-engine/compare/v3.3...v4.0
[3.3]: https://github.com/kami-lel/kaye-engine/compare/v3.2...v3.3
[3.2]: https://github.com/kami-lel/kaye-engine/compare/v3.1...v3.2
[3.1]: https://github.com/kami-lel/kaye-engine/compare/v3.0...v3.1
[3.0]: https://github.com/kami-lel/kaye-engine/compare/v2.2.1...v3.0
[2.2.1]: https://github.com/kami-lel/kaye-engine/compare/v2.2...v2.2.1
[2.2]: https://github.com/kami-lel/kaye-engine/compare/v2.1...v2.2
[2.1]: https://github.com/kami-lel/kaye-engine/compare/v2.0...v2.1
[2.0]: https://github.com/kami-lel/kaye-engine/compare/v1.4...v2.0
[1.4]: https://github.com/kami-lel/kaye-engine/compare/v1.3...v1.4
[1.3]: https://github.com/kami-lel/kaye-engine/compare/v1.2...v1.3
[1.2]: https://github.com/kami-lel/kaye-engine/compare/v1.1...v1.2
[1.1]: https://github.com/kami-lel/kaye-engine/compare/v1.0...v1.1
[1.0]: https://github.com/kami-lel/kaye-engine/releases/tag/v1.0

[^format]: CHANGELOG format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/); Version scheme adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).
