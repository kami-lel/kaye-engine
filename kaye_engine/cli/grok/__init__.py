"""
CLI subcommand for xAI Grok: the ``grok`` terminal and the Agents Window.
"""

import os
from pathlib import Path

from kaye_engine import LOGGER_NAME

# constants  ###################################################################

# appended to every grok subcommand's help description
GROK_DOC_DESCRIPTION = """

see support for xAI Grok on Github:

    https://github.com/kami-lel/kaye-engine/blob/main/docs/grok-doc.md"""

# sublogger for all grok subcommands
LOGGER_GROK_NAME = LOGGER_NAME + ".grok"

# registered exportable names used for the Grok AGENTS.md prompt export
_chat_exportable_name = None
_merged_coder_exportable_name = None


def get_grok_home():
    """
    :return: ``$GROK_HOME`` when set, else ``~/.grok``
    :rtype: Path
    """
    grok_home = os.environ.get("GROK_HOME")
    if grok_home:
        return Path(grok_home)
    return Path.home() / ".grok"
