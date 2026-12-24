"""
export.py

define ``export_grok_marketplace``
"""

from kaye_engine.cli.claude.plugin_marketplace_name import (
    get_marketplace_name,
)
from kaye_engine.cli.grok.platform import GROK_PLATFORM
from kaye_engine.cli.plugin_platform import export as platform_export


def export_grok_marketplace(root, *, render_profile=None, platform=None):
    """
    export every consumer's Grok plugin into ``<root>/plugins/`` and write
    the surface's marketplace manifest listing them, named after the repo


    :param root: the marketplace root
    :type root: Path-like
    :param render_profile: forwarded to every skill render
    :type render_profile: RenderProfile, optional
    :param platform: the Grok platform to write for; the terminal one
            when omitted
    :type platform: GrokPlatform, optional
    :return: path to the written marketplace manifest
    :rtype: Path
    """
    return platform_export.export_marketplace(
        platform or GROK_PLATFORM,
        root,
        get_marketplace_name(),
        render_profile=render_profile,
    )
