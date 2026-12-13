"""
place.py

define ``place_grok_payload`` -- the Grok Build placer: merge a payload into
an existing Grok folder, enable its plugins by a text edit of
``config.toml``, and place the Agents Window half into the Cursor folder
when given one; follows the Grok Build section of
``docs/installer-algorithm-doc.md``, as do the Windows and Linux installers
"""

import json
import re
from pathlib import Path

import kamilog
from kaye_engine.badge import NEW_BADGE
from kaye_engine.cli.dry_run import is_dry_run
from kaye_engine.cli.grok import LOGGER_GROK_NAME
from kaye_engine.cli.grok.build.config_text import merge_config_text
from kaye_engine.cli.placing import (
    fail,
    place_file,
    place_folder,
    replace_via_temp,
)
from kaye_engine.deed import track

__all__ = ("place_grok_payload",)

# logger  ######################################################################
logger = kamilog.getLogger(LOGGER_GROK_NAME)

# constants  ###################################################################
_AGENTS = "AGENTS.md"
_CONFIG = "config.toml"
_USER_RULES = "user-rules.md"
_USER_RULES_DEST = "kaye-user-rules.md"
_TERMINAL_MANIFEST = Path(".grok-plugin") / "plugin.json"
_WINDOW_MANIFEST = Path(".cursor-plugin") / "plugin.json"
_NAME = re.compile(r"[A-Za-z0-9._-]+")
_COMPAT_HEADER = re.compile(
    r"^[ \t]*\[compat\.claude\][ \t]*(?:#[^\r\n]*)?(?=\r?$)", re.M
)
_TABLE = re.compile(r"^[ \t]*\[", re.M)
_AGENTS_OFF = re.compile(r"^[ \t]*agents[ \t]*=[ \t]*false\b", re.M)


# Public API  ##################################################################
def place_grok_payload(
    payload_folder, grok_folder, cursor_folder=None, claude_folder=None
):
    """
    merge the payload into the Grok folder, idempotently

    places ``AGENTS.md`` (a differing one is backed up first) and each
    ``plugins/NAME`` folder, then enables the plugins in ``config.toml`` by
    a text edit that leaves every other byte alone, see
    :func:`merge_config_text`; with ``cursor_folder``, also places each
    ``window/plugins/NAME`` under ``CURSOR_FOLDER/plugins/local`` and copies
    ``window/user-rules.md`` beside ``AGENTS.md``; every input is checked
    before the first write; under a dry run the same verdicts are reported
    and nothing is written

    :param payload_folder: folder holding ``AGENTS.md``, ``plugins/`` and
            optionally ``window/``, see the Payload section of the doc
    :type payload_folder: Path-like
    :param grok_folder: the Grok folder to install into, ``GROK_FOLDER``
    :type grok_folder: Path-like
    :param cursor_folder: the Cursor folder, ``CURSOR_FOLDER``, given only
            with ``--agents-window``; ``None`` leaves the window half out
    :type cursor_folder: Path-like or None
    :param claude_folder: the Claude folder whose ``CLAUDE.md`` the clash
            check reads, default ``~/.claude``
    :type claude_folder: Path-like or None
    :raises SystemExit: exit code 1, when a check or a step fails
    :return: path to the Grok folder
    :rtype: Path
    """
    payload = Path(payload_folder)
    grok = Path(grok_folder)
    window = None if cursor_folder is None else Path(cursor_folder)
    claude = (
        Path.home() / ".claude" if claude_folder is None
        else Path(claude_folder)
    )

    # 1 preflight: nothing is written before every check passed
    logger.enter("preflight: check payload and config, write nothing")
    if not (payload / _AGENTS).is_file():
        _fail("payload has no " + _AGENTS)
    logger.debug("pass: payload has " + _AGENTS)
    names = _read_plugins(payload / "plugins", _TERMINAL_MANIFEST)
    if not names:
        _fail("payload lists no terminal plugin")
    logger.debug("pass: {} terminal plugin(s)".format(len(names)))
    window_names = []
    if window is not None:
        if not (payload / "window" / _USER_RULES).is_file():
            _fail("payload has no window/" + _USER_RULES)
        window_names = _read_plugins(
            payload / "window" / "plugins", _WINDOW_MANIFEST
        )
        if not window_names:
            _fail("payload lists no Agents Window plugin")
        logger.debug(
            "pass: {} Agents Window plugin(s)".format(len(window_names))
        )
    config_path = grok / _CONFIG
    config_text = _read_config(config_path)
    config = merge_config_text(config_text, names)

    if not grok.is_dir():
        with track(logger).create_dir(grok):
            if not is_dry_run():
                grok.mkdir(parents=True)

    logger.enter("merge AGENTS.md")
    place_file(logger, payload / _AGENTS, grok / _AGENTS)
    for name in names:
        logger.enter("swap plugin folder " + name)
        _place_plugin(
            payload / "plugins" / name, grok / "plugins" / name
        )
    logger.enter("merge config.toml")
    _place_config(config_path, config)

    if window is not None:
        logger.enter("place Agents Window plugins into " + str(window))
        for name in window_names:
            _place_plugin(
                payload / "window" / "plugins" / name,
                window / "plugins" / "local" / name,
            )
        logger.enter("place " + _USER_RULES_DEST)
        place_file(
            logger,
            payload / "window" / _USER_RULES,
            grok / _USER_RULES_DEST,
        )
        logger.info(
            "paste {} into Customize, Rules in the Agents Window".format(
                _USER_RULES_DEST
            )
        )

    clash_text = config.text if config.outcome == "edit" else config_text
    _warn_clash(claude, clash_text)
    return grok


# Auxiliaries  #################################################################
def _fail(message):
    fail(logger, message)


def _read_plugins(root, manifest):
    """
    :return: the plugin folder names under ``root``, sorted; each folder
            holds ``manifest`` naming it, and each name is safe in TOML
    :rtype: list[str]
    """
    if not root.is_dir():
        return []
    names = []
    for folder in sorted(p for p in root.iterdir() if p.is_dir()):
        path = folder / manifest
        if not path.is_file():
            _fail("{} has no {}".format(folder, manifest))
        try:
            data = json.loads(path.read_text(encoding="utf-8-sig"))
        except (OSError, ValueError) as err:
            _fail("{} is not valid JSON: {}".format(path, err))
        if not isinstance(data, dict) or data.get("name") != folder.name:
            _fail("{} name differs from its folder name".format(path))
        if not _NAME.fullmatch(folder.name):
            _fail("plugin name {} has a character config.toml cannot hold"
                  .format(folder.name))
        names.append(folder.name)
    return names


def _read_config(path):
    """
    :return: the ``config.toml`` text with its BOM kept; blank when absent
    :rtype: str
    """
    if not path.exists():
        return ""
    try:
        return path.read_bytes().decode("utf-8")
    except (OSError, ValueError) as err:
        _fail("{} is not readable: {}".format(path, err))


def _place_plugin(src, dest):
    """
    make ``dest`` equal ``src``, creating its parent folder when absent
    """
    if not dest.parent.is_dir():
        with track(logger).create_dir(dest.parent):
            if not is_dry_run():
                dest.parent.mkdir(parents=True)
    place_folder(logger, src, dest, label="plugin folder")


def _place_config(path, config):
    """
    write the edited ``config.toml`` when the edit changed it; report the
    names left off and, for a shape the edit does not touch, the lines to add
    """
    for name in config.warned:
        logger.warning(
            "{}: {} left off, listed in disabled".format(_CONFIG, name)
        )
    if config.outcome == "manual":
        logger.warning(
            "{}: a shape the edit does not touch, add by hand:".format(
                _CONFIG
            )
        )
        for line in config.lines:
            logger.warning("    " + line)
        return
    if config.outcome == "unchanged":
        logger.skip("unchanged " + str(path))
        return
    for name in config.added:
        logger.info("enable {} in {}".format(name, _CONFIG), badges=NEW_BADGE)
    with track(logger).save_config(path):
        replace_via_temp(logger, path, config.text.encode("utf-8"))


def _warn_clash(claude, text):
    """
    warn when ``CLAUDE.md`` is in the Claude folder and the Grok config does
    not switch its loading off, the two lines the user adds to config.toml
    """
    if not (claude / "CLAUDE.md").is_file():
        return
    if _compat_agents_off(text):
        return
    logger.warning(
        "Grok also loads {}: add these 2 lines to ~/.grok/{}".format(
            claude / "CLAUDE.md", _CONFIG
        )
    )
    logger.warning("    [compat.claude]")
    logger.warning("    agents = false")


def _compat_agents_off(text):
    """
    :return: whether the ``[compat.claude]`` table sets ``agents = false``
    :rtype: bool
    """
    head = _COMPAT_HEADER.search(text)
    if head is None:
        return False
    nxt = _TABLE.search(text, head.end())
    end = nxt.start() if nxt else len(text)
    return _AGENTS_OFF.search(text, head.end(), end) is not None
