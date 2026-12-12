"""
tests/cli/grok/grok_plugin_test.py

test: ``grok plugin`` -- the Grok ``.grok-plugin/plugin.json``, one plugin
per consumer, the ``grok``/``k`` group and its ``plugin``/``p`` subcommand
"""

import json
from argparse import ArgumentParser
from unittest.mock import patch

import pytest
from kaye_engine.cli.grok.main import register_cli_grok_parser
from kaye_engine.cli.grok.plugin import parser as plugin_parser
from kaye_engine.cli.grok.plugin.export import export_grok_plugins_as_folders
from kaye_engine.cli.grok.plugin.manifest import GrokPluginManifest
from kaye_engine.cli.plugin_platform import package_meta
from kaye_engine.consumer import register_consumer
from kaye_engine.exportable import exportable_registry
from kaye_engine.prompt.blueprint import BlueprintRegistry, create_blueprint
from kaye_engine.prompt.prompt_corpus_loader import clear_corpus_tree

from tests.consumer_helper import isolated_consumers
from tests.corpus_helper import load_corpus_from_sources


class _FakeMetadata:
    def __init__(self, name):
        self._name = name

    def get(self, key, default=None):
        if key == "Author-email":
            return "Author {0} <{0}@example.com>".format(self._name)
        return default

    def get_all(self, _):
        return None

    def __getitem__(self, key):
        return "0.0.1" if key == "Version" else "summary of " + self._name


@pytest.fixture
def two_consumers():
    clear_corpus_tree()
    load_corpus_from_sources(["# R\n"])
    entries = {
        name: BlueprintRegistry(
            canonical_name=name, blueprint=create_blueprint(), consumer=owner
        )
        for name, owner in (("one-skill", "pkg-one"), ("two-skill", "pkg-two"))
    }
    with isolated_consumers(), patch.dict(
        exportable_registry, entries, clear=True
    ), patch.object(package_meta, "metadata") as meta_mock:
        register_consumer("Package One", "pkg-one", "1.1.0")
        register_consumer("Package Two", "pkg-two", "2.2.0")
        meta_mock.side_effect = _FakeMetadata
        yield
    clear_corpus_tree()


def _read(path):
    return json.loads(path.read_text(encoding="utf-8"))


class TestStructure:

    def test_group_and_plugin_aliases(_):
        root = ArgumentParser()
        register_cli_grok_parser(root.add_subparsers())

        for argv in (["grok", "plugin"], ["k", "p"]):
            assert callable(root.parse_args(argv).func)

    def test_default_folder_is_grok_home_plugins(_, monkeypatch, tmp_path):
        monkeypatch.setenv("GROK_HOME", str(tmp_path))

        assert plugin_parser._get_default_grok_plugins_folder() == (
            tmp_path / "plugins"
        )

    def test_default_folder_is_home_grok_plugins_unset(_, monkeypatch):
        monkeypatch.delenv("GROK_HOME", raising=False)

        assert plugin_parser._get_default_grok_plugins_folder().parts[-2:] == (
            ".grok",
            "plugins",
        )


class TestHeader:

    def test_empty_fields_are_omitted(_):
        manifest = GrokPluginManifest(name="kaye")

        assert manifest.manifest_dict() == {"name": "kaye"}

    def test_author_email_nests_under_author(_):
        manifest = GrokPluginManifest(
            name="kaye",
            version="1.0.0",
            description="desc",
            author_name="Ann",
            author_email="ann@example.com",
        )

        assert manifest.manifest_dict() == {
            "name": "kaye",
            "version": "1.0.0",
            "description": "desc",
            "author": {"name": "Ann", "email": "ann@example.com"},
        }


class TestContent:

    def test_one_plugin_per_consumer_w_grok_manifest(
        _, two_consumers, tmp_path
    ):
        roots = export_grok_plugins_as_folders(tmp_path)

        assert [r.name for r in roots] == ["pkg-one", "pkg-two"]
        manifest = _read(tmp_path / "pkg-two" / ".grok-plugin" / "plugin.json")
        assert manifest["name"] == "pkg-two"
        assert manifest["version"] == "2.2.0"
        assert not (tmp_path / "pkg-two" / "plugin.json").exists()
        skills = tmp_path / "pkg-two" / "skills"
        assert [p.name for p in skills.iterdir()] == ["two-skill"]

    def test_consumer_name_narrows_to_one_plugin(_, two_consumers, tmp_path):
        export_grok_plugins_as_folders(tmp_path, consumer_name="pkg-one")

        assert [p.name for p in tmp_path.iterdir()] == ["pkg-one"]
