"""
window_platform.py

define ``GrokWindowPlatform``, ``GROK_WINDOW_PLATFORM`` -- the xAI Grok
Agents Window ``PluginPlatform``: ``.cursor-plugin/plugin.json`` per plugin
"""

from kaye_engine.cli.grok.platform import GrokPlatform
from kaye_engine.cli.grok.plugin.manifest import GrokWindowPluginManifest

__all__ = ("GROK_WINDOW_PLATFORM", "GrokWindowPlatform")


class GrokWindowPlatform(GrokPlatform):  #######################################
    """
    the xAI Grok Agents Window plugin platform
    """

    name = "grok-window"
    default_surface = ("grok-window",)
    manifest_class = GrokWindowPluginManifest


# the one Agents Window platform instance every exporter shares
GROK_WINDOW_PLATFORM = GrokWindowPlatform()
