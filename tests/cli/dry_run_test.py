"""
dry_run_test.py

Unit Tests (using pytest) for:

build_dry_run_parent_parser, enable_dry_run, disable_dry_run, is_dry_run
"""

import importlib
import json
import pkgutil
import re
from argparse import ArgumentParser
from unittest.mock import patch

import kamilog
import pytest

import kaye_engine.cli

from kaye_engine.badge import NEW_BADGE, OWR_BADGE
from kaye_engine.consumer import Consumer

from kaye_engine.cli import dry_run
from kaye_engine.cli.claude.plugin import export_zip as plugin_export_zip
from kaye_engine.cli.claude.plugin.manifest import ManifestPluginJson
from kaye_engine.cli.frontmatter_doc import FrontmatterDoc
from kaye_engine.cli.dry_run import (
    apply_dry_run_arg,
    build_dry_run_parent_parser,
    disable_dry_run,
    enable_dry_run,
    is_dry_run,
)


# auxiliaries  ##################################################################
@pytest.fixture(autouse=True)
def _reset_dry_run():
    disable_dry_run()
    yield
    disable_dry_run()


# TestParser  ####################################################################
class TestParser:
    @staticmethod
    def _parse(argv):
        parser = ArgumentParser(parents=[build_dry_run_parent_parser()])
        return parser.parse_args(argv)

    def test_default_is_live(_):
        assert _parse_default() is False

    def test_flag_sets_true(_):
        assert TestParser._parse(["--dry-run"]).dry_run is True

    def test_short_flag_sets_true(_):
        assert TestParser._parse(["-n"]).dry_run is True

    def test_builds_fresh_parser_per_call(_):
        assert build_dry_run_parent_parser() is not build_dry_run_parent_parser()


def _parse_default():
    return TestParser._parse([]).dry_run


# TestSwitch  ####################################################################
class TestSwitch:
    def test_starts_live(_):
        assert is_dry_run() is False

    def test_enable_turns_on(_):
        enable_dry_run()
        assert is_dry_run() is True

    def test_disable_turns_off(_):
        enable_dry_run()
        disable_dry_run()
        assert is_dry_run() is False

    def test_every_cli_logger_constant_is_listed(_):
        found = set()
        for info in pkgutil.walk_packages(
            kaye_engine.cli.__path__, "kaye_engine.cli."
        ):
            module = importlib.import_module(info.name)
            found.update(
                value
                for attr, value in vars(module).items()
                if re.fullmatch(r"LOGGER_\w*NAME", attr)
            )

        assert found
        assert found <= set(dry_run._LOGGER_NAMES)

    @pytest.mark.parametrize("name", dry_run._LOGGER_NAMES)
    def test_enable_badges_every_engine_logger(_, name):
        enable_dry_run()
        assert kamilog.getLogger(name)._persistent_badges == (dry_run.DRY_BADGE,)

    @pytest.mark.parametrize("name", dry_run._LOGGER_NAMES)
    def test_disable_clears_every_engine_logger(_, name):
        enable_dry_run()
        disable_dry_run()
        assert kamilog.getLogger(name)._persistent_badges == ()


# TestApplyArg  ##################################################################
class TestApplyDryRunArg:
    def test_true_enables(_):
        apply_dry_run_arg(_Args(True))
        assert is_dry_run() is True

    def test_false_resets_a_previous_enable(_):
        enable_dry_run()
        apply_dry_run_arg(_Args(False))
        assert is_dry_run() is False

    def test_missing_attribute_counts_as_live(_):
        apply_dry_run_arg(object())
        assert is_dry_run() is False


class _Args:
    def __init__(self, dry_run):
        self.dry_run = dry_run


# TestWritersUnderDryRun  #########################################################
class TestWritersUnderDryRun:
    """each writer reports its deed with the dry badge, touches no disk"""

    @staticmethod
    def _badges(caplog):
        return [rec.badges for rec in caplog.records if hasattr(rec, "badges")]

    def test_frontmatter_doc_writes_nothing(_, tmp_path, caplog):
        class _Doc(FrontmatterDoc):
            def _render_frontmatter(self):
                return "a: 1\n"

        enable_dry_run()
        with caplog.at_level("DEBUG"):
            _Doc().write(tmp_path / "doc.md")

        assert not (tmp_path / "doc.md").exists()
        assert (dry_run.DRY_BADGE, NEW_BADGE) in (
            TestWritersUnderDryRun._badges(caplog)
        )

    def test_frontmatter_doc_writes_when_live(_, tmp_path):
        class _Doc(FrontmatterDoc):
            def _render_frontmatter(self):
                return "a: 1\n"

        _Doc().write(tmp_path / "doc.md")

        assert (tmp_path / "doc.md").is_file()

    def test_plugin_manifest_writes_nothing(_, tmp_path):
        enable_dry_run()
        with ManifestPluginJson(tmp_path / "plug") as manifest:
            manifest.name = "x"

        assert not (tmp_path / "plug").exists()

    def test_plugin_manifest_writes_when_live(_, tmp_path):
        with ManifestPluginJson(tmp_path / "plug") as manifest:
            manifest.name = "x"

        written = tmp_path / "plug" / ".claude-plugin" / "plugin.json"
        assert json.loads(written.read_text(encoding="utf-8"))["name"] == "x"

    def test_plugin_zip_creates_nothing(_, tmp_path, caplog):
        enable_dry_run()
        destination = tmp_path / "out"
        consumer = Consumer("Plug", "plug", "1")
        with caplog.at_level("DEBUG"):
            plugin_export_zip.export_plugin_as_zip(
                destination, consumer, zip_stem=lambda c: "plug-claude-1"
            )

        assert not destination.exists()
        assert "plug-claude-1.zip" in caplog.text


# TestExistingFileUnderDryRun  ###################################################
class TestExistingFileUnderDryRun:
    """a dry run reaches the verdict a live run would, writing nothing"""

    class _Doc(FrontmatterDoc):
        body = "body"

        def _render_frontmatter(self):
            return "a: 1\n"

    @staticmethod
    def _badges(caplog):
        return [rec.badges for rec in caplog.records if hasattr(rec, "badges")]

    def test_identical_file_is_skipped_under_dry_badge(_, tmp_path, caplog):
        path = tmp_path / "doc.md"
        TestExistingFileUnderDryRun._Doc().write(path)

        enable_dry_run()
        with caplog.at_level("DEBUG"):
            TestExistingFileUnderDryRun._Doc().write(path)

        assert [rec.levelno for rec in caplog.records] == [kamilog.SKIP]
        assert not any(
            OWR_BADGE in (badges or ())
            for badges in TestExistingFileUnderDryRun._badges(caplog)
        )

    def test_changed_file_is_overwrite_under_dry_badge(_, tmp_path, caplog):
        path = tmp_path / "doc.md"
        path.write_text("stale", encoding="utf-8")

        enable_dry_run()
        with caplog.at_level("DEBUG"):
            TestExistingFileUnderDryRun._Doc().write(path)

        assert path.read_text(encoding="utf-8") == "stale"
        assert (dry_run.DRY_BADGE, OWR_BADGE) in (
            TestExistingFileUnderDryRun._badges(caplog)
        )


# TestGrokLogger  ###############################################################
class TestGrokLogger:
    def test_grok_logger_wears_the_dry_badge(_, caplog):
        enable_dry_run()

        kamilog.getLogger("kaye-engine.grok").warning("plan")

        assert dry_run.DRY_BADGE in caplog.records[-1].badges


# TestWiring  ####################################################################
class TestWiring:
    @pytest.mark.parametrize(
        "argv",
        [
            ["skill", "-a", "F"],
            ["claude", "skills"],
            ["continue"],
            ["hermes", "F"],
            ["export-json"],
            ["claude", "plugin"],
            ["claude", "marketplace"],
            ["claude", "code"],
            ["claude", "vs-code-extension"],
            ["build-github-release-assets", "OUT"],
            ["build-github-marketplace", "OUT"],
            ["codex", "plugin"],
            ["codex", "marketplace"],
            ["codex", "skills"],
        ],
    )
    def test_command_accepts_dry_run(_, argv):
        from kaye_engine.cli.cli_main import register_cli_main_parser

        parser, _sub = register_cli_main_parser()

        assert parser.parse_args(argv + ["--dry-run"]).dry_run is True
