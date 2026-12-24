"""
tests/cli/grok/grok_user_prompt_test.py

test: ``grok user-system-prompt`` -- the Chat prompt by default, the merged
Coder prompt with ``-c``, both rendered for the ``grok`` surface
"""

from argparse import ArgumentParser
from unittest.mock import MagicMock, patch

from kaye_engine.cli.grok.main import register_cli_grok_parser
from kaye_engine.cli.grok.user_prompt import export as user_prompt_export


def _parse(*argv):
    root = ArgumentParser()
    register_cli_grok_parser(root.add_subparsers())
    return root.parse_args(["grok", "user-system-prompt", *argv])


class TestStructure:

    def test_usp_alias_and_coder_flag(_):
        root = ArgumentParser()
        register_cli_grok_parser(root.add_subparsers())

        assert root.parse_args(["k", "usp", "-c"]).coder is True
        assert root.parse_args(["k", "usp"]).coder is False


class TestContent:

    def test_chat_by_default_coder_with_flag(_):
        chat = MagicMock()
        coder = MagicMock()
        chat.content.return_value = "chat text"
        coder.content.return_value = "coder text"
        with patch.object(
            user_prompt_export, "get_grok_chat_exportable", return_value=chat
        ), patch.object(
            user_prompt_export,
            "get_grok_merged_coder_exportable",
            return_value=coder,
        ):
            assert (
                user_prompt_export.generate_grok_user_system_prompt()
                == "chat text"
            )
            assert (
                user_prompt_export.generate_grok_user_system_prompt(
                    use_coder=True
                )
                == "coder text"
            )
