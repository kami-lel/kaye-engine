"""
grok_release_helper.py

stand-ins for the Grok half of ``build-github-release-assets``, so release
tests need no ``setup_grok_cli`` corpus
"""

import contextlib
from pathlib import Path
from unittest.mock import MagicMock, patch

from kaye_engine.cli.github_release import parser as release_parser


def fake_grok_payload(folder, *, render_profile=None):
    (Path(folder) / "AGENTS.md").write_text("grok\n", encoding="utf-8")


def fake_grok_prompt(*, use_coder=False, render_profile=None):
    return "grok coder\n" if use_coder else "grok chat\n"


@contextlib.contextmanager
def fake_grok_release():
    with patch.multiple(
        release_parser,
        generate_grok_payload=fake_grok_payload,
        generate_grok_user_system_prompt=fake_grok_prompt,
        get_grok_chat_exportable=MagicMock(),
        get_grok_merged_coder_exportable=MagicMock(),
    ):
        yield
