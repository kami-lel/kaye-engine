"""
tests/cli/grok/grok_marketplace_test.py

test: ``grok marketplace`` -- the terminal and Agents Window marketplace
manifests, one plugin entry per consumer, each source resolving to a folder
"""

import json
from types import SimpleNamespace
from unittest.mock import patch

import kamilog
from kaye_engine.cli.grok.marketplace import export as marketplace_export
from kaye_engine.cli.grok.marketplace.manifest import (
    GrokMarketplace,
    GrokMarketplacePlugin,
    GrokWindowMarketplace,
)
from kaye_engine.cli.grok.window_platform import GROK_WINDOW_PLATFORM
from kaye_engine.cli.grok.platform import GROK_PLATFORM

from tests.cli.grok.grok_plugin_test import two_consumers

__all__ = ("two_consumers",)

_LOGGER = kamilog.getLogger("kaye_engine.cli.grok.test")


def _read(path):
    return json.loads(path.read_text(encoding="utf-8"))


class TestManifest:

    def test_terminal_manifest_folder_is_grok_plugin(_, tmp_path):
        path = GrokMarketplace(
            name="kaye",
            plugins=[GrokMarketplacePlugin("a", "./plugins/a")],
        ).write(_LOGGER, tmp_path)

        expected = tmp_path / ".grok-plugin" / "marketplace.json"
        assert path == expected.resolve()
        assert _read(path) == {
            "name": "kaye",
            "plugins": [{"name": "a", "source": "./plugins/a"}],
        }

    def test_window_manifest_folder_is_cursor_plugin(_, tmp_path):
        path = GrokWindowMarketplace(name="kaye").write(_LOGGER, tmp_path)

        assert path.parent.name == ".cursor-plugin"


class TestPlatformEntries:

    def test_terminal_source_keeps_dot_slash(_):
        entry = GROK_PLATFORM.build_marketplace_entry(
            _consumer("a"), None, "./plugins/a"
        )

        assert entry.path == "./plugins/a"

    def test_window_source_drops_dot_slash(_):
        entry = GROK_WINDOW_PLATFORM.build_marketplace_entry(
            _consumer("a"), None, "./plugins/a"
        )

        assert entry.path == "plugins/a"


class TestContent:

    def test_each_consumer_listed_and_resolves(_, two_consumers, tmp_path):
        with patch.object(
            marketplace_export, "get_marketplace_name", return_value="kaye"
        ):
            path = marketplace_export.export_grok_marketplace(
                tmp_path, platform=GROK_WINDOW_PLATFORM
            )

        data = _read(path)
        assert [p["name"] for p in data["plugins"]] == ["pkg-one", "pkg-two"]
        for entry in data["plugins"]:
            assert not entry["source"].startswith("./")
            assert (tmp_path / entry["source"] / ".cursor-plugin").is_dir()
        assert path.parent.name == ".cursor-plugin"


def _consumer(name):
    return SimpleNamespace(canonical_name=name)
