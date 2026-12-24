"""
tests/cli/grok/grok_skills_test.py

test: ``grok skills`` -- every exportable as a skill folder, the ``s``
alias, the ``$GROK_HOME`` default folder, the surfaces refused
"""

from argparse import ArgumentParser

import pytest
from kaye_engine.cli.grok.main import register_cli_grok_parser

from tests.cli.grok.grok_plugin_test import two_consumers  # noqa: F401


def _root():
    root = ArgumentParser()
    register_cli_grok_parser(root.add_subparsers())
    return root


class TestStructure:

    def test_skills_aliases(_):
        for argv in (["grok", "skills"], ["k", "s"]):
            assert callable(_root().parse_args(argv).func)

    def test_default_folder_honors_grok_home(
        _, two_consumers, monkeypatch, tmp_path  # noqa: F811
    ):
        monkeypatch.setenv("GROK_HOME", str(tmp_path))
        args = _root().parse_args(["grok", "skills"])

        args.func(args)

        assert (tmp_path / "skills" / "one-skill" / "SKILL.md").is_file()


class TestContent:

    def test_writes_every_exportable_as_skill(
        _, two_consumers, tmp_path  # noqa: F811
    ):
        args = _root().parse_args(["grok", "skills", str(tmp_path)])

        args.func(args)

        assert sorted(p.name for p in tmp_path.iterdir()) == [
            "one-skill",
            "two-skill",
        ]
        assert (tmp_path / "one-skill" / "SKILL.md").is_file()

    def test_other_surface_refused(_, two_consumers, tmp_path):  # noqa: F811
        args = _root().parse_args(
            ["grok", "skills", str(tmp_path), "-u", "codex"]
        )

        with pytest.raises(SystemExit):
            args.func(args)

    def test_window_without_folder_writes_nothing(
        _, two_consumers, monkeypatch, tmp_path  # noqa: F811
    ):
        monkeypatch.setenv("GROK_HOME", str(tmp_path))
        args = _root().parse_args(["grok", "skills", "-u", "grok-window"])

        with pytest.raises(SystemExit):
            args.func(args)

        assert not list(tmp_path.iterdir())
