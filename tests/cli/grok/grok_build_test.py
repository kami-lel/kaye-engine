"""
tests/cli/grok/grok_build_test.py

test: ``grok build`` -- stage 1 payload joined to stage 2 placing, against
temp folders only
"""

import io
import json
import tarfile
from argparse import ArgumentParser
from pathlib import Path
from unittest.mock import patch

import pytest
from kaye_engine import setup_grok_cli
from kaye_engine.cli import grok
from kaye_engine.cli.grok.build.payload import generate_grok_payload
from kaye_engine.cli.github_release.grok_installer_linux import (
    build_grok_linux_installer,
)
from kaye_engine.cli.grok.main import register_cli_grok_parser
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
        return default

    def get_all(self, _):
        return None

    def __getitem__(self, key):
        return "0.0.1" if key == "Version" else "summary of " + self._name


@pytest.fixture(autouse=True)
def _consumer(tmp_path, monkeypatch):
    # HOME is a temp folder, so no test reads or writes a real home
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    monkeypatch.delenv("GROK_HOME", raising=False)
    saved = (grok._chat_exportable_name, grok._merged_coder_exportable_name)
    clear_corpus_tree()
    load_corpus_from_sources(["# R\n"])
    entries = {
        "coder": BlueprintRegistry(
            canonical_name="coder",
            blueprint=create_blueprint(),
            consumer="pkg-one",
        )
    }
    with isolated_consumers(), patch.dict(
        exportable_registry, entries, clear=True
    ), patch.object(package_meta, "metadata", side_effect=_FakeMetadata):
        register_consumer("Package One", "pkg-one", "1.1.0")
        setup_grok_cli("coder", "coder")
        yield
    grok._chat_exportable_name, grok._merged_coder_exportable_name = saved
    clear_corpus_tree()


def _run(*argv):
    root = ArgumentParser()
    register_cli_grok_parser(root.add_subparsers())
    args = root.parse_args(["grok", "build", *map(str, argv)])
    args.func(args)


def _snapshot(folder):
    return {
        str(p.relative_to(folder)): p.read_bytes()
        for p in sorted(Path(folder).rglob("*"))
        if p.is_file()
    }


class TestStructure:

    def test_agents_window_is_opt_in(_):
        root = ArgumentParser()
        register_cli_grok_parser(root.add_subparsers())

        assert root.parse_args(["k", "b"]).agents_window is None
        args = root.parse_args(["k", "b", "--agents-window"])
        assert args.agents_window.name == ".cursor"

    def test_surface_is_refused(_, tmp_path):
        with pytest.raises(SystemExit):
            _run(tmp_path / "grok", "--surface", "grok")

        assert not (tmp_path / "grok").exists()


class TestPayload:

    def test_both_halves(_, tmp_path):
        generate_grok_payload(tmp_path)

        for name in (
            "AGENTS.md",
            "plugins/pkg-one/.grok-plugin/plugin.json",
            "plugins/pkg-one/skills/coder/SKILL.md",
            "window/user-rules.md",
            "window/plugins/pkg-one/.cursor-plugin/plugin.json",
            "window/plugins/pkg-one/skills/coder/SKILL.md",
        ):
            assert (tmp_path / name).is_file(), name


class TestContent:

    def test_places_prompt_and_enabled_plugin_only(_, tmp_path):
        folder = tmp_path / "grok"

        _run(folder)

        assert (folder / "AGENTS.md").is_file()
        manifest = folder / "plugins/pkg-one/.grok-plugin/plugin.json"
        assert json.loads(manifest.read_text())["name"] == "pkg-one"
        assert '"pkg-one"' in (folder / "config.toml").read_text()
        assert not (folder / "kaye-user-rules.md").exists()
        assert not list(tmp_path.rglob(".cursor"))

    def test_rerun_changes_nothing_and_backs_up_nothing(_, tmp_path):
        folder = tmp_path / "grok"
        _run(folder)
        before = _snapshot(folder)

        _run(folder)

        assert _snapshot(folder) == before
        assert not list(folder.rglob("*.bak"))

    def test_dry_run_writes_nothing(_, tmp_path):
        _run(tmp_path / "grok", "--dry-run")

        assert not (tmp_path / "grok").exists()

    def test_agents_window_places_the_window_half(_, tmp_path):
        _run(tmp_path / "grok", "--agents-window", tmp_path / "cursor")

        local = tmp_path / "cursor/plugins/local/pkg-one"
        assert (local / ".cursor-plugin/plugin.json").is_file()
        assert (tmp_path / "grok/kaye-user-rules.md").is_file()


class TestReleaseInstaller:

    def test_unpacked_linux_installer_holds_the_payload(_, tmp_path):
        direct = generate_grok_payload(tmp_path / "direct")
        run = tmp_path / "installer.run"

        build_grok_linux_installer(run, generate_grok_payload)

        archive = run.read_bytes()
        archive = archive[archive.index(b"\x1f\x8b") :]
        with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
            tar.extractall(tmp_path / "out", filter="data")
        assert _snapshot(tmp_path / "out" / "payload") == _snapshot(direct)
