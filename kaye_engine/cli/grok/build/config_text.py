"""
config_text.py

define ``merge_config_text`` -- the text-level ``config.toml`` edit of
``docs/installer-algorithm-doc.md`` (Config Edit): add plugin names to
``[plugins] enabled`` by inserting spans of the original text, so every
byte outside them survives; the golden vectors in
``tests/cli/grok-config-merge-vectors.json`` bind this module and its two
installer twins (``install-grok.sh``, ``place-payload-into-grok-folder.ps1``)
"""

import re
from collections import namedtuple

__all__ = ("ConfigResult", "merge_config_text")

# result of an edit; ``outcome``: ``edit``, ``unchanged``, or ``manual``
# (a shape this edit does not touch: the text is returned as it was, and
# ``lines`` holds the lines the user adds by hand); ``added``: names newly
# enabled; ``warned``: names left off because ``disabled`` holds them
ConfigResult = namedtuple("ConfigResult", "text outcome added warned lines")

_BOM = "﻿"
_HEADER = re.compile(r"^[ \t]*\[plugins\][ \t]*(?:#[^\r\n]*)?(?=\r?$)", re.M)
_ANY_HEADER = re.compile(r"^[ \t]*\[", re.M)
_ODD_FORM = re.compile(
    r"^[ \t]*(?:\[\[[ \t]*plugins[ \t]*\]\]|plugins[ \t]*[.=])", re.M
)
_ENABLED = re.compile(r"^[ \t]*enabled[ \t]*=[ \t]*", re.M)
_ENABLED_DOTTED = re.compile(r"^[ \t]*enabled[ \t]*\.", re.M)
_DISABLED = re.compile(r"^[ \t]*disabled[ \t]*=[ \t]*", re.M)
_COMMENT = re.compile(r"#[^\r\n]*")


# Public API  ##################################################################
def merge_config_text(text, plugins):
    """
    enable plugin names under ``[plugins] enabled`` in ``config.toml`` text

    only missing names are added, at the end of the array; a name listed in
    ``disabled`` is left off and reported; a file with a shape this edit does
    not touch (inline table, dotted key, array of tables, a second
    ``[plugins]`` header, or a non-string array) is returned unchanged

    :param text: the file's text; a leading BOM is kept as it was; blank
        text starts a new file
    :type text: str
    :param plugins: names to enable, as ``[plugins] enabled`` holds them
    :type plugins: list[str]
    :return: the edited text, the outcome, names added, names warned, and
        the lines to add by hand when the outcome is ``manual``
    :rtype: ConfigResult
    """
    names = list(plugins)
    bom = _BOM if text.startswith(_BOM) else ""
    text = text[len(bom):]
    eol = "\r\n" if "\r\n" in text else "\n"

    if not text.strip():
        body = _section(eol, names)
        return ConfigResult(bom + body, "edit", names, [], [])
    if _ODD_FORM.search(text):
        return _manual(bom + text, names)

    headers = list(_HEADER.finditer(text))
    if len(headers) > 1:
        return _manual(bom + text, names)
    if not headers:
        return _append_section(bom, text, eol, names)
    return _edit_section(bom, text, eol, names, headers[0])


# Auxiliaries  #################################################################
def _quote(name):
    return '"' + name + '"'


def _enabled_line(names):
    return "enabled = [" + ", ".join(_quote(n) for n in names) + "]"


def _section(eol, names):
    return "[plugins]" + eol + _enabled_line(names) + eol


def _manual(text, names):
    lines = ["[plugins]", _enabled_line(names)]
    return ConfigResult(text, "manual", [], [], lines)


def _append_section(bom, text, eol, names):
    """
    :return: ``text`` with a ``[plugins]`` table appended at the end
    """
    if not text.endswith(eol):
        text += eol
    text += eol + _section(eol, names)
    return ConfigResult(bom + text, "edit", names, [], [])


def _section_end(text, pos):
    """
    :return: the index of the next table header after ``pos``, or the end
    """
    nxt = _ANY_HEADER.search(text, pos)
    return nxt.start() if nxt else len(text)


def _scan_array(text, start, limit):
    """
    read a flat array of basic or literal strings, comments allowed

    :param start: index of the array's ``[``
    :param limit: index no array byte may pass
    :return: the names, the index of its ``]``, and the index after its last
        string (``None`` when no string); ``None`` for any other shape
    :rtype: tuple[list[str], int, int or None] or None
    """
    names, last_end, i = [], None, start + 1
    while i < limit:
        char = text[i]
        if char == "]":
            return names, i, last_end
        if char in "\"'":
            end = text.find(char, i + 1, limit)
            if end == -1:
                return None
            inner = text[i + 1:end]
            if "\\" in inner or "\n" in inner or "\r" in inner:
                return None
            names.append(inner)
            last_end = end + 1
            i = end + 1
            continue
        if char == "#":
            nl = text.find("\n", i, limit)
            if nl == -1:
                return None
            i = nl
            continue
        if char in ", \t\r\n":
            i += 1
            continue
        return None
    return None


def _append_names(text, names, eol, open_at, scan):
    """
    :param open_at: index of the array's ``[``
    :param scan: the ``_scan_array`` result for that array
    :return: ``text`` with ``names`` added at the end of the array, or
        ``None`` when the array's ``]`` does not start its own line
    """
    close, last_end = scan[1], scan[2]
    start = open_at + 1
    if "\n" not in text[start:close]:
        body = text[start:close]
        stripped = body.rstrip()
        joined = ", ".join(_quote(n) for n in names)
        rest = body[len(stripped):]
        if not stripped.strip():
            new_body = joined
        elif stripped.endswith(","):
            new_body = stripped + " " + joined + "," + rest
        else:
            new_body = stripped + ", " + joined + rest
        return text[:start] + new_body + text[close:]

    line_start = text.rfind("\n", 0, close) + 1
    if text[line_start:close].strip(" \t"):
        return None
    indent = "  "
    if last_end is not None:
        last_line = text.rfind("\n", 0, last_end) + 1
        lead = text[last_line:last_end]
        indent = lead[:len(lead) - len(lead.lstrip(" \t"))]
    new = "".join(indent + _quote(n) + "," + eol for n in names)
    head = text[:line_start]
    tail = text[line_start:]
    if last_end is not None:
        seg = _COMMENT.sub("", text[last_end:close])
        if "," not in seg:
            head = text[:last_end] + "," + text[last_end:line_start]
    return head + new + tail


def _disabled_names(text, r_start, r_end):
    """
    :return: the names in the table's ``disabled`` array, empty when the
            key is absent; ``None`` when the array is not a flat string array
    :rtype: list[str] or None
    """
    off = _DISABLED.search(text, r_start, r_end)
    if off is None:
        return []
    off_at = off.end()
    scan = _scan_array(text, off_at, r_end)
    if text[off_at:off_at + 1] != "[" or scan is None:
        return None
    return scan[0]


def _edit_section(bom, text, eol, names, head):
    """
    :return: the result for a file whose ``[plugins]`` table is ``head``
    """
    r_start = head.end()
    r_end = _section_end(text, r_start)
    if _ENABLED_DOTTED.search(text, r_start, r_end):
        return _manual(bom + text, names)

    off_names = _disabled_names(text, r_start, r_end)
    if off_names is None:
        return _manual(bom + text, names)

    enabled = _ENABLED.search(text, r_start, r_end)
    if enabled is None:
        todo = [n for n in names if n not in off_names]
        warned = [n for n in names if n in off_names]
        out = text[:r_start] + eol + _enabled_line(todo) + text[r_start:]
        return ConfigResult(bom + out, "edit", todo, warned, [])

    on_at = enabled.end()
    on_scan = _scan_array(text, on_at, r_end)
    if text[on_at:on_at + 1] != "[" or on_scan is None:
        return _manual(bom + text, names)
    on_names = on_scan[0]

    missing = [n for n in names if n not in on_names]
    warned = [n for n in missing if n in off_names]
    todo = [n for n in missing if n not in off_names]
    if not todo:
        return ConfigResult(bom + text, "unchanged", [], warned, [])

    out = _append_names(text, todo, eol, on_at, on_scan)
    if out is None:
        return _manual(bom + text, names)
    return ConfigResult(bom + out, "edit", todo, warned, [])
