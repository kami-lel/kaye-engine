"""
tests/cli/grok/grok_setup_test.py

test:
- setup_grok_cli: chat and coder names optional; getters exit 1 unset
- the ``grok`` group, alias ``k``, prints its help
"""

from argparse import ArgumentParser

import pytest
from kaye_engine import setup_grok_cli
from kaye_engine.cli import grok
from kaye_engine.cli.grok.exportable_name import (
    get_grok_chat_exportable,
    get_grok_merged_coder_exportable,
)
from kaye_engine.cli.grok.main import register_cli_grok_parser


@pytest.fixture(autouse=True)
def _isolate_globals():
    saved = (grok._chat_exportable_name, grok._merged_coder_exportable_name)
    yield
    grok._chat_exportable_name, grok._merged_coder_exportable_name = saved


class TestStructure:

    @pytest.mark.parametrize("command", ["grok", "k"])
    def test_group_prints_help(_, command, capsys):
        root = ArgumentParser()
        register_cli_grok_parser(root.add_subparsers())
        args = root.parse_args([command])

        args.func(args)

        assert "support xAI Grok" in capsys.readouterr().out


class TestHeader:

    def test_setup_without_names_is_allowed(_):
        setup_grok_cli()

        assert grok._chat_exportable_name is None
        assert grok._merged_coder_exportable_name is None

    @pytest.mark.parametrize(
        "getter",
        [get_grok_chat_exportable, get_grok_merged_coder_exportable],
    )
    def test_unset_name_exits_one_naming_setup(_, getter, caplog):
        setup_grok_cli()

        with pytest.raises(SystemExit) as info:
            getter()

        assert info.value.code == 1
        assert "setup_grok_cli" in caplog.text

    def test_unknown_name_exits_one(_, caplog):
        setup_grok_cli("no-such-exportable")

        with pytest.raises(SystemExit):
            get_grok_chat_exportable()

        assert "unknown exportable" in caplog.text
