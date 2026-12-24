"""
tests/cli/grok/grok_window_plugin_test.py

test: ``grok plugin --surface grok-window`` -- the Agents Window
``.cursor-plugin/plugin.json`` per consumer, and the surfaces refused
"""

import json
from argparse import ArgumentParser
from unittest.mock import patch

import kamilog
import pytest
from kaye_engine.cli.grok.main import register_cli_grok_parser
from kaye_engine.cli.grok.plugin import parser as plugin_parser
from kaye_engine.cli.grok.plugin.export import export_grok_plugins_as_folders
from kaye_engine.cli.grok.plugin.manifest import GrokWindowPluginManifest
from kaye_engine.cli.grok.window_platform import (
    GROK_WINDOW_PLATFORM,
    select_grok_platform,
)

from tests.cli.grok.grok_plugin_test import two_consumers

__all__ = ("two_consumers",)


_LOGGER = kamilog.getLogger("kaye_engine.cli.grok.test")


def _read(path):
    return json.loads(path.read_text(encoding="utf-8"))


class TestSurfaceSelection:

    def test_grok_and_window_pick_their_platform(_):
        assert select_grok_platform(["grok"]).name == "grok"
        assert (
            select_grok_platform(["grok-window"]).name
            == "grok-window"
        )

    @pytest.mark.parametrize(
        "names", [("codex",), ("claude",), ("grok", "grok-window")]
    )
    def test_other_surfaces_refused(_, names):
        with pytest.raises(ValueError):
            select_grok_platform(names)


class TestWindowManifest:

    def test_window_manifest_folder_is_cursor_plugin(_, tmp_path):
        manifest = GrokWindowPluginManifest(name="kaye", version="1.0.0")

        path = manifest.write(_LOGGER, tmp_path / "kaye")

        assert path == tmp_path / "kaye" / ".cursor-plugin" / "plugin.json"
        assert _read(path) == {"name": "kaye", "version": "1.0.0"}


class TestWindowContent:

    def test_each_consumer_gets_cursor_manifest_only(
        _, two_consumers, tmp_path
    ):
        roots = export_grok_plugins_as_folders(
            tmp_path, platform=GROK_WINDOW_PLATFORM
        )

        assert [r.name for r in roots] == ["pkg-one", "pkg-two"]
        manifest = tmp_path / "pkg-two" / ".cursor-plugin" / "plugin.json"
        assert _read(manifest)["version"] == "2.2.0"
        assert not (tmp_path / "pkg-two" / ".grok-plugin").exists()


    def test_window_without_folder_writes_nothing(
        _, two_consumers, monkeypatch, tmp_path  # noqa: F811
    ):
        monkeypatch.setenv("GROK_HOME", str(tmp_path))
        root = ArgumentParser()
        register_cli_grok_parser(root.add_subparsers())
        args = root.parse_args(["grok", "plugin", "-u", "grok-window"])

        with patch.object(
            plugin_parser, "check_setup_for_plugin_cli"
        ), patch.object(plugin_parser, "get_default_consumer"), pytest.raises(
            SystemExit
        ):
            args.func(args)

        assert not list(tmp_path.iterdir())
