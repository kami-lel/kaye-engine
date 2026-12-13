"""
platform.py

define ``GrokPlatform``, ``GROK_PLATFORM`` -- the xAI Grok terminal
``PluginPlatform``: ``.grok-plugin/plugin.json`` per plugin
"""

import kamilog
from kaye_engine.cli.grok import LOGGER_GROK_NAME
from kaye_engine.cli.grok.marketplace.manifest import (
    GrokMarketplace,
    GrokMarketplacePlugin,
)
from kaye_engine.cli.grok.plugin.manifest import GrokPluginManifest
from kaye_engine.cli.plugin_platform.package_meta import get_plugin_keywords
from kaye_engine.cli.plugin_platform.platform import PluginPlatform

__all__ = ("GROK_PLATFORM", "GrokPlatform")

# logger  ######################################################################
logger = kamilog.getLogger(LOGGER_GROK_NAME)


class GrokPlatform(PluginPlatform):  ###########################################
    """
    the xAI Grok terminal plugin platform
    """

    name = "grok"
    default_surface = ("grok",)
    logger_name = LOGGER_GROK_NAME
    manifest_class = GrokPluginManifest
    marketplace_class = GrokMarketplace

    def write_plugin_manifest(self, plugin_root, consumer, meta):
        plugin_name = consumer.canonical_name
        self.manifest_class(
            name=plugin_name,
            version=consumer.version,
            description=meta.summary,
            author_name=meta.author_name,
            author_email=meta.author_email,
            homepage=meta.homepage,
            repository=meta.repository,
            keywords=get_plugin_keywords(meta, plugin_name),
        ).write(logger, plugin_root)

    def build_marketplace_entry(self, consumer, meta, source):
        return GrokMarketplacePlugin(
            name=consumer.canonical_name, path=source
        )

    def write_marketplace_manifest(self, root, name, entries, engine_meta):
        return self.marketplace_class(name=name, plugins=list(entries)).write(
            logger, root
        )


# the one Grok terminal platform instance every exporter shares
GROK_PLATFORM = GrokPlatform()
