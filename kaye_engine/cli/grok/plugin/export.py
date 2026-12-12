"""
export.py

define ``export_grok_plugins_as_folders``
"""

from kaye_engine.cli.grok.platform import GROK_PLATFORM
from kaye_engine.cli.plugin_platform import export as platform_export


def export_grok_plugins_as_folders(
    parent_folder,
    *,
    render_profile=None,
    consumer_name=None,
    platform=GROK_PLATFORM,
):
    """
    export every consumer holding an exportable as its own Grok plugin
    folder: ``<parent_folder>/<consumer>/`` with
    ``.grok-plugin/plugin.json`` and ``skills/``


    :param parent_folder: destination directory to write the plugins into
    :type parent_folder: Path-like
    :param render_profile: forwarded to every skill render
    :type render_profile: RenderProfile, optional
    :param consumer_name: export only the consumer of this canonical
            name; every plugin consumer when ``None``
    :type consumer_name: str, optional
    :return: path of each created plugin directory
    :rtype: list[Path]
    :param platform: the Grok platform to write for; the terminal one
            when omitted
    :type platform: GrokPlatform, optional
    :raises ValueError: when ``consumer_name`` matches no plugin consumer
    """
    return platform_export.export_plugins_as_folders(
        platform,
        parent_folder,
        render_profile=render_profile,
        consumer_name=consumer_name,
    )
