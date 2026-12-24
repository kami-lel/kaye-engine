"""
manifest.py

define ``GrokPluginManifest``
"""

from dataclasses import dataclass, field
from pathlib import Path

from kaye_engine.cli.plugin_platform.json_file import write_json_file

__all__ = ("GrokPluginManifest", "GrokWindowPluginManifest")


@dataclass
class GrokPluginManifest:
    """
    metadata of one Grok plugin, written as ``.grok-plugin/plugin.json``;
    empty fields are omitted
    """

    name: str
    version: str = ""
    description: str = ""
    author_name: str = ""
    author_email: str = ""
    homepage: str = ""
    repository: str = ""
    keywords: list = field(default_factory=list)

    # constants  ===============================================================

    GROK_DIR = ".grok-plugin"
    ROOT_FILE = "plugin.json"

    # Public API  ==============================================================

    def manifest_dict(self):
        """
        :return: the Grok ``plugin.json`` content
        :rtype: dict
        """
        data = {"name": self.name}
        for key, val in (
            ("version", self.version),
            ("description", self.description),
        ):
            if val:
                data[key] = val
        if self.author_name:
            author = {"name": self.author_name}
            if self.author_email:
                author["email"] = self.author_email
            data["author"] = author
        for key, val in (
            ("homepage", self.homepage),
            ("repository", self.repository),
            ("keywords", self.keywords),
        ):
            if val:
                data[key] = val
        return data

    def write(self, logger, plugin_root):
        """
        write the manifest into ``plugin_root``


        :param logger: logger every deed reports through
        :type logger: kamilog.Logger
        :param plugin_root: the plugin's own folder
        :type plugin_root: Path-like
        :return: path of the written manifest
        :rtype: Path
        """
        manifest_path = Path(plugin_root) / self.GROK_DIR / self.ROOT_FILE
        write_json_file(logger, manifest_path, self.manifest_dict())
        return manifest_path


@dataclass
class GrokWindowPluginManifest(GrokPluginManifest):
    """
    metadata of one Agents Window plugin, written as
    ``.cursor-plugin/plugin.json``; the same fields as the terminal one
    """

    GROK_DIR = ".cursor-plugin"
