"""
place.py

define ``place_vs_code_payload`` -- stage 2 of the VS Code extension
export: merge a payload into an existing Claude folder, register its
marketplace and enable its plugins; follows
``docs/installer-algorithm-doc.md``, as do
``place-payload-into-claude-folder.ps1`` and ``install.sh``
"""

import json
# kept for the placing tests, which patch os and shutil through this module
import os  # noqa: F401
import shutil  # noqa: F401
from pathlib import Path

import kamilog
from kaye_engine.badge import NEW_BADGE
from kaye_engine.cli.claude import LOGGER_CLAUDE_NAME
from kaye_engine.cli.dry_run import is_dry_run
from kaye_engine.cli.placing import (
    fail,
    place_file,
    place_folder,
    replace_via_temp,
)
from kaye_engine.cli.claude.vs_code.settings_text import (
    MARKETS_KEY,
    PLUGINS_KEY,
    merge_settings_text,
)
from kaye_engine.deed import track

__all__ = ("place_vs_code_payload",)

# logger  ######################################################################
logger = kamilog.getLogger(LOGGER_CLAUDE_NAME)

# constants  ###################################################################
_MARKETPLACE_JSON = Path(".claude-plugin") / "marketplace.json"
_SETTINGS_KEYS = (MARKETS_KEY, PLUGINS_KEY)
_BOM = "﻿"


# Public API  ##################################################################
def place_vs_code_payload(payload_folder, claude_folder):
    """
    merge the payload into the Claude folder, idempotently

    backs up a differing ``CLAUDE.md`` to ``CLAUDE.md.TS.bak`` then
    replaces it, swaps the marketplace folder in through a sibling temp
    name, and adds the marketplace and its plugins to ``settings.json``
    (``extraKnownMarketplaces``, ``enabledPlugins``) by a text edit that
    leaves every other byte alone, see :func:`merge_settings_text`; every
    input is checked before the first write; under a dry run the same
    verdicts are reported and nothing is written


    :param payload_folder: folder holding ``CLAUDE.md`` and one marketplace
            folder, see :func:`generate_vs_code_payload`
    :type payload_folder: Path-like
    :param claude_folder: the ``.claude/`` folder to install into
    :type claude_folder: Path-like
    :raises SystemExit: exit code 1, when a check or a step fails
    :return: path to the installed marketplace.json
    :rtype: Path
    """
    payload = Path(payload_folder)
    claude = Path(claude_folder)

    # 0 locate, 1 preflight: nothing is written before every check passed
    logger.enter("preflight: check payload and settings, write nothing")
    folders = [
        d for d in sorted(payload.iterdir())
        if (d / _MARKETPLACE_JSON).is_file()
    ] if payload.is_dir() else []
    if len(folders) != 1:
        _fail("expected exactly 1 marketplace folder in payload")
    market = folders[0].name
    logger.debug("pass: 1 marketplace folder in payload: " + market)
    if not (payload / "CLAUDE.md").is_file():
        _fail("payload has no CLAUDE.md")
    logger.debug("pass: payload has CLAUDE.md")
    name, plugins = _read_manifest(folders[0] / _MARKETPLACE_JSON, market)
    logger.debug(
        "pass: marketplace {} lists {} plugin(s)".format(name, len(plugins))
    )
    settings_path = claude / "settings.json"
    settings_text, has_bom = _read_settings(settings_path)
    logger.debug(
        "pass: settings.json {}".format(
            "readable" if settings_path.exists() else "absent, starts empty"
        )
    )

    if not claude.is_dir():
        with track(logger).create_dir(claude):
            if not is_dry_run():
                claude.mkdir(parents=True)

    logger.enter("merge CLAUDE.md")
    place_file(logger, payload / "CLAUDE.md", claude / "CLAUDE.md")
    logger.enter("swap marketplace folder " + market)
    place_folder(logger, payload / market, claude / market)
    logger.enter("merge settings.json")
    try:
        _merge_settings(
            settings_path, settings_text, has_bom, name, plugins,
            claude / market,
        )
    except SystemExit:
        logger.critical(
            "settings.json not updated: CLAUDE.md and {} are placed, "
            "a rerun is safe".format(market)
        )
        raise

    return claude / market / _MARKETPLACE_JSON


# Auxiliaries  #################################################################
def _fail(message):
    fail(logger, message)


def _load_text(text, path):
    try:
        return json.loads(text)
    except ValueError as err:
        _fail("{} is not valid JSON: {}".format(path, err))


def _load_json(path):
    try:
        text = path.read_text(encoding="utf-8-sig")
    except (OSError, ValueError) as err:
        _fail("{} is not valid JSON: {}".format(path, err))
    return _load_text(text, path)


def _read_manifest(path, market):
    """
    :return: the marketplace name and the names of its plugins
    :rtype: tuple[str, list[str]]
    """
    manifest = _load_json(path)
    name = manifest.get("name") if isinstance(manifest, dict) else None
    plugins = manifest.get("plugins") if isinstance(manifest, dict) else None
    if not isinstance(name, str) or not isinstance(plugins, list):
        _fail("{} lacks a name or a plugins list".format(path))
    if name != market:
        _fail("marketplace name differs from its folder name")
    names = [p.get("name") if isinstance(p, dict) else None for p in plugins]
    if not names or not all(isinstance(n, str) and n for n in names):
        _fail("marketplace lists no plugin, or one has no name")
    return name, names


def _read_settings(path):
    """
    :return: the file's text, BOM stripped, blank when absent, and whether
            it had a BOM; fails on invalid JSON or a key of the wrong type
    :rtype: tuple[str, bool]
    """
    if not path.exists():
        return "", False
    try:
        text = path.read_bytes().decode("utf-8")
    except (OSError, ValueError) as err:
        _fail("{} is not valid JSON: {}".format(path, err))
    has_bom = text.startswith(_BOM)
    text = text[len(_BOM):] if has_bom else text
    if not text.strip():
        return "", has_bom
    settings = _load_text(text, path)
    if not isinstance(settings, dict) or not all(
        isinstance(settings.get(key, {}), dict) for key in _SETTINGS_KEYS
    ):
        _fail("settings.json has a key of the wrong type")
    return text, has_bom


def _merge_settings(path, text, has_bom, name, plugins, market_folder):
    folder = str(market_folder.resolve())
    result = merge_settings_text(text, name, plugins, folder)
    if result.kept:
        logger.warning(
            "settings.json: kept existing marketplace {}".format(name)
        )
    elif not any(item.startswith("marketplace") for item in result.added):
        logger.skip("keep marketplace {}: already registered".format(name))
    for key in result.present:
        logger.skip("keep {}: already {}".format(
            key, _load_text(result.text, path)[PLUGINS_KEY][key]
        ))

    if not result.added:
        logger.skip("unchanged " + str(path))
        return

    _verify_merge(result.text, path, name, plugins, folder)
    for item in result.added:
        logger.info("add {} to settings.json".format(item), badges=NEW_BADGE)
    data = ((_BOM if has_bom else "") + result.text).encode("utf-8")
    with track(logger).save_config(path):
        replace_via_temp(logger, path, data)


def _verify_merge(text, path, name, plugins, folder):
    """
    fail, writing nothing, when the edited text no longer parses or lacks
    what the merge promised
    """
    settings = _load_text(text, path)
    markets = settings.get(MARKETS_KEY, {})
    enabled = settings.get(PLUGINS_KEY, {})
    source = markets.get(name, {}).get("source", {})
    if (
        source.get("source") == "directory" and source.get("path") != folder
    ) or not all("{}@{}".format(p, name) in enabled for p in plugins):
        _fail("{} merge produced a wrong result, nothing written".format(path))
