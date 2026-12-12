"""
manifest.py

define ``GrokMarketplacePlugin``, ``GrokMarketplace``,
``GrokWindowMarketplace``
"""

from dataclasses import dataclass, field
from pathlib import Path

from kaye_engine.cli.plugin_platform.json_file import write_json_file

__all__ = (
    "GrokMarketplace",
    "GrokMarketplacePlugin",
    "GrokWindowMarketplace",
)


@dataclass
class GrokMarketplacePlugin:
    """
    one plugin entry of a Grok marketplace, a local plugin folder
    """

    name: str
    path: str

    def as_dict(self):
        """
        :return: the JSON object of this entry
        :rtype: dict
        """
        return {"name": self.name, "source": self.path}


@dataclass
class GrokMarketplace:
    """
    a Grok marketplace catalog, written as
    ``<root>/.grok-plugin/marketplace.json``; every plugin ``path`` is
    relative to ``root``
    """

    name: str
    plugins: list = field(default_factory=list)

    # constants  ===============================================================

    MANIFEST_DIR = ".grok-plugin"
    ROOT_FILE = "marketplace.json"

    # Public API  ==============================================================

    def as_dict(self):
        """
        :return: the JSON object of the catalog
        :rtype: dict
        """
        return {
            "name": self.name,
            "plugins": [p.as_dict() for p in self.plugins],
        }

    def write(self, logger, root):
        """
        :param logger: logger every deed reports through
        :type logger: kamilog.Logger
        :param root: the marketplace root
        :type root: Path-like
        :return: path to the written catalog
        :rtype: Path
        """
        path = Path(root) / self.MANIFEST_DIR / self.ROOT_FILE
        write_json_file(logger, path, self.as_dict())
        return path.resolve()


@dataclass
class GrokWindowMarketplace(GrokMarketplace):
    """
    a Agents Window marketplace catalog, written as
    ``<root>/.cursor-plugin/marketplace.json``
    """

    MANIFEST_DIR = ".cursor-plugin"
