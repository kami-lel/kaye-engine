"""
window_platform.py

define ``GrokWindowPlatform``, ``GROK_WINDOW_PLATFORM`` -- the xAI Grok
Agents Window ``PluginPlatform``: ``.cursor-plugin/plugin.json`` per plugin
"""

from kaye_engine.cli.grok.marketplace.manifest import GrokWindowMarketplace
from kaye_engine.cli.grok.platform import GROK_PLATFORM, GrokPlatform
from kaye_engine.cli.grok.plugin.manifest import GrokWindowPluginManifest

__all__ = (
    "GROK_WINDOW_PLATFORM",
    "GrokWindowPlatform",
    "select_grok_platform",
)


class GrokWindowPlatform(GrokPlatform):  #######################################
    """
    the xAI Grok Agents Window plugin platform
    """

    name = "grok-window"
    default_surface = ("grok-window",)
    manifest_class = GrokWindowPluginManifest
    marketplace_class = GrokWindowMarketplace

    def build_marketplace_entry(self, consumer, meta, source):
        # the window's source carries no ./ prefix
        return super().build_marketplace_entry(
            consumer, meta, source.removeprefix("./")
        )


# the one Agents Window platform instance every exporter shares
GROK_WINDOW_PLATFORM = GrokWindowPlatform()


def select_grok_platform(surface_names):
    """
    :param surface_names: the ``--surface`` names chosen
    :type surface_names: Iterable[str]
    :return: the platform those surfaces write for
    :rtype: PluginPlatform
    :raises ValueError: when the surfaces are neither ``grok`` nor
            ``grok-window``
    """
    names = tuple(surface_names)
    if names == ("grok",):
        return GROK_PLATFORM
    if names == ("grok-window",):
        return GROK_WINDOW_PLATFORM
    raise ValueError(
        "grok takes --surface grok or grok-window, not: " + ", ".join(names)
    )
