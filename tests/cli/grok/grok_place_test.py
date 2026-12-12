"""
tests/cli/grok/grok_place_test.py

Unit Tests (using pytest) for:

place_grok_payload: fresh, repeated, changed, refused, dry run, the window
half, the clash warning, and config.toml lines left for hand edit
"""

import json
import logging

import pytest
import tomllib

from kaye_engine.cli.dry_run import disable_dry_run, enable_dry_run
from kaye_engine.cli.grok import LOGGER_GROK_NAME
from kaye_engine.cli.grok.build.place import place_grok_payload

NAMES = ("pa", "pb")


# auxiliaries  #################################################################
@pytest.fixture(autouse=True)
def _live():
    disable_dry_run()
    yield
    disable_dry_run()


def _payload(root, *, names=NAMES, window=False, agents="prompt\n"):
    (root / "AGENTS.md").parent.mkdir(parents=True, exist_ok=True)
    (root / "AGENTS.md").write_text(agents, encoding="utf-8")
    for name in names:
        manifest = root / "plugins" / name / ".grok-plugin" / "plugin.json"
        manifest.parent.mkdir(parents=True)
        manifest.write_text(json.dumps({"name": name}), encoding="utf-8")
        skill = root / "plugins" / name / "skills" / "x" / "SKILL.md"
        skill.parent.mkdir(parents=True)
        skill.write_text("skill " + name, encoding="utf-8")
    if window:
        (root / "window").mkdir()
        (root / "window" / "user-rules.md").write_text(
            "rules\n", encoding="utf-8"
        )
        for name in names:
            manifest = (
                root / "window" / "plugins" / name / ".cursor-plugin"
                / "plugin.json"
            )
            manifest.parent.mkdir(parents=True)
            manifest.write_text(json.dumps({"name": name}), encoding="utf-8")
    return root


@pytest.fixture
def payload(tmp_path):
    return _payload(tmp_path / "payload")


@pytest.fixture
def grok(tmp_path):
    return tmp_path / "grok"


@pytest.fixture
def claude(tmp_path):
    return tmp_path / "claude"


def _enabled(grok):
    return tomllib.loads(
        (grok / "config.toml").read_text(encoding="utf-8")
    )["plugins"]["enabled"]


def _messages(caplog):
    return [r.getMessage() for r in caplog.records]


class TestHeader:

    def test_fresh_install_places_prompt_plugins_and_config(
        self, payload, grok, claude
    ):
        place_grok_payload(payload, grok, claude_folder=claude)

        assert (grok / "AGENTS.md").read_text(encoding="utf-8") == "prompt\n"
        for name in NAMES:
            assert (grok / "plugins" / name / "skills" / "x"
                    / "SKILL.md").is_file()
        assert _enabled(grok) == list(NAMES)

    def test_returns_grok_folder(self, payload, grok, claude):
        assert place_grok_payload(payload, grok, claude_folder=claude) == grok


class TestContent:

    def test_second_run_changes_nothing_and_makes_no_backup(
        self, payload, grok, claude
    ):
        place_grok_payload(payload, grok, claude_folder=claude)
        before = sorted(p.name for p in grok.iterdir())
        config = (grok / "config.toml").read_text(encoding="utf-8")

        place_grok_payload(payload, grok, claude_folder=claude)

        assert sorted(p.name for p in grok.iterdir()) == before
        assert (grok / "config.toml").read_text(encoding="utf-8") == config
        assert not list(grok.glob("*.bak"))

    def test_changed_prompt_is_backed_up_then_replaced(
        self, payload, grok, claude
    ):
        place_grok_payload(payload, grok, claude_folder=claude)
        (payload / "AGENTS.md").write_text("new\n", encoding="utf-8")

        place_grok_payload(payload, grok, claude_folder=claude)

        assert (grok / "AGENTS.md").read_text(encoding="utf-8") == "new\n"
        baks = list(grok.glob("AGENTS.md.*.bak"))
        assert len(baks) == 1
        assert baks[0].read_text(encoding="utf-8") == "prompt\n"

    def test_foreign_plugin_survives(self, payload, grok, claude):
        (grok / "plugins" / "other").mkdir(parents=True)
        (grok / "plugins" / "other" / "keep.txt").write_text("x")

        place_grok_payload(payload, grok, claude_folder=claude)

        assert (grok / "plugins" / "other" / "keep.txt").is_file()

    def test_disabled_name_is_left_off_and_warned(
        self, payload, grok, claude, caplog
    ):
        grok.mkdir()
        (grok / "config.toml").write_text(
            '[plugins]\ndisabled = ["pb"]\n', encoding="utf-8"
        )

        with caplog.at_level(logging.WARNING, logger=LOGGER_GROK_NAME):
            place_grok_payload(payload, grok, claude_folder=claude)

        assert _enabled(grok) == ["pa"]
        assert any("pb left off" in m for m in _messages(caplog))

    def test_manual_config_shape_is_untouched_and_lines_logged(
        self, payload, grok, claude, caplog
    ):
        grok.mkdir()
        before = 'plugins = { enabled = [] }\n'
        (grok / "config.toml").write_text(before, encoding="utf-8")

        with caplog.at_level(logging.WARNING, logger=LOGGER_GROK_NAME):
            place_grok_payload(payload, grok, claude_folder=claude)

        assert (grok / "config.toml").read_text(encoding="utf-8") == before
        assert any('enabled = ["pa", "pb"]' in m for m in _messages(caplog))


class TestWindow:

    def test_window_half_goes_to_cursor_folder_and_rules_beside_prompt(
        self, tmp_path, grok, claude
    ):
        payload = _payload(tmp_path / "payload", window=True)
        cursor = tmp_path / "cursor"

        place_grok_payload(
            payload, grok, cursor_folder=cursor, claude_folder=claude
        )

        for name in NAMES:
            manifest = (
                cursor / "plugins" / "local" / name / ".cursor-plugin"
                / "plugin.json"
            )
            assert manifest.is_file()
        assert (grok / "kaye-user-rules.md").read_text(
            encoding="utf-8"
        ) == "rules\n"

    def test_no_cursor_folder_leaves_window_half_out(
        self, tmp_path, grok, claude
    ):
        payload = _payload(tmp_path / "payload", window=True)

        place_grok_payload(payload, grok, claude_folder=claude)

        assert not (grok / "kaye-user-rules.md").exists()
        assert not (tmp_path / "cursor").exists()


class TestClash:

    def test_warns_when_claude_prompt_loads_and_compat_unset(
        self, payload, grok, claude, caplog
    ):
        claude.mkdir()
        (claude / "CLAUDE.md").write_text("claude\n", encoding="utf-8")

        with caplog.at_level(logging.WARNING, logger=LOGGER_GROK_NAME):
            place_grok_payload(payload, grok, claude_folder=claude)

        messages = _messages(caplog)
        assert any("Grok also loads" in m for m in messages)
        assert "    [compat.claude]" in messages
        assert "    agents = false" in messages

    def test_silent_when_compat_agents_is_false(
        self, payload, grok, claude, caplog
    ):
        claude.mkdir()
        (claude / "CLAUDE.md").write_text("claude\n", encoding="utf-8")
        grok.mkdir()
        (grok / "config.toml").write_text(
            "[compat.claude]\nagents = false\n", encoding="utf-8"
        )

        with caplog.at_level(logging.WARNING, logger=LOGGER_GROK_NAME):
            place_grok_payload(payload, grok, claude_folder=claude)

        assert not any("Grok also loads" in m for m in _messages(caplog))


class TestRefusal:

    def test_missing_prompt_refuses_before_any_write(
        self, payload, grok, claude
    ):
        (payload / "AGENTS.md").unlink()

        with pytest.raises(SystemExit) as exc:
            place_grok_payload(payload, grok, claude_folder=claude)

        assert exc.value.code == 1
        assert not grok.exists()

    def test_bad_manifest_refuses_before_any_write(
        self, payload, grok, claude
    ):
        (payload / "plugins" / "pa" / ".grok-plugin" / "plugin.json"
         ).write_text("{ not json", encoding="utf-8")

        with pytest.raises(SystemExit):
            place_grok_payload(payload, grok, claude_folder=claude)

        assert not grok.exists()

    def test_manifest_name_must_match_folder(self, payload, grok, claude):
        (payload / "plugins" / "pa" / ".grok-plugin" / "plugin.json"
         ).write_text(json.dumps({"name": "other"}), encoding="utf-8")

        with pytest.raises(SystemExit):
            place_grok_payload(payload, grok, claude_folder=claude)

        assert not grok.exists()


class TestDryRun:

    def test_dry_run_writes_nothing(self, payload, grok, claude):
        enable_dry_run()
        try:
            place_grok_payload(payload, grok, claude_folder=claude)
        finally:
            disable_dry_run()

        assert not grok.exists()
