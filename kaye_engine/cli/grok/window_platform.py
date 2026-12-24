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
    "resolve_grok_folder",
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


def resolve_grok_folder(folder, surface_names, default_folder):
    """
    pick the destination of an export: the terminal's folders are no default
    for the Agents Window, whose files would overwrite the terminal's

    :param folder: the folder given on the command line, else ``None``
    :type folder: Path or None
    :param surface_names: the ``--surface`` names chosen
    :type surface_names: Iterable[str]
    :param default_folder: the terminal folder used when none is given
    :type default_folder: Path
    :return: the folder to write into
    :rtype: Path
    :raises ValueError: when no folder is given for ``grok-window``, or the
            surfaces are refused by :func:`select_grok_platform`
    """
    platform = select_grok_platform(surface_names)
    if folder is not None:
        return folder
    if platform is GROK_WINDOW_PLATFORM:
        raise ValueError(
            "--surface grok-window needs FOLDER: the default is the"
            " terminal's"
        )
    return default_folder
