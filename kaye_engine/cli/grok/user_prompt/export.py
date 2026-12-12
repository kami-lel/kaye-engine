"""
export.py

define ``generate_grok_user_system_prompt``
"""

from kaye_engine.cli.grok.exportable_name import (
    get_grok_chat_exportable,
    get_grok_merged_coder_exportable,
)


def generate_grok_user_system_prompt(*, use_coder=False, render_profile=None):
    """
    :param use_coder: whether to render the merged Coder exportable
            instead of the plain Chat exportable
    :type use_coder: bool
    :param render_profile: forwarded to ``exportable.content(...)``
    :type render_profile: RenderProfile, optional
    :return: the rendered Grok global prompt
    :rtype: str
    """
    exportable = (
        get_grok_merged_coder_exportable()
        if use_coder
        else get_grok_chat_exportable()
    )
    return exportable.content(profile=render_profile)
