"""
settings_text.py

define ``merge_settings_text`` -- the text-level ``settings.json`` merge of
``docs/installer-algorithm-doc.md`` (Settings Merge): register a
marketplace and enable its plugins by inserting or replacing spans of the
original text, so every byte outside them survives; the golden vectors in
``tests/cli/settings-merge-vectors.json`` bind this module and its two
installer twins (``install.sh``, ``place-payload-into-claude-folder.ps1``)
"""

import json
from collections import namedtuple

__all__ = ("MergeResult", "merge_settings_text")

MARKETS_KEY = "extraKnownMarketplaces"
PLUGINS_KEY = "enabledPlugins"

# result of a merge; ``kept``: the marketplace entry exists in a shape this
# merge does not touch; ``present``: the plugin keys already there
MergeResult = namedtuple("MergeResult", "text added kept present")

_WS = " \t\r\n"
_Member = namedtuple("_Member", "key ws_start key_start value_start value_end")


# Public API  ##################################################################
def merge_settings_text(text, name, plugins, path):
    """
    add the marketplace and its plugins to ``settings.json`` text

    only missing members are inserted; a ``directory`` marketplace entry
    with another ``source.path`` has that one string replaced; an existing
    plugin key stays, ``false`` included; text must be valid JSON, BOM
    already stripped, with both keys, when present, holding objects

    :param text: the file's text; blank text starts a new document
    :type text: str
    :param name: the marketplace name
    :type name: str
    :param plugins: names of the plugins to enable, as ``plugin@name``
    :type plugins: list[str]
    :param path: the installed marketplace folder
    :type path: str
    :return: the edited text, what was added, and what was kept or present
    :rtype: MergeResult
    """
    if not text.strip():
        text = "{}\n"
    added, present, kept = [], [], False

    text = _ensure_object(text, [MARKETS_KEY])
    entry = _find(text, [MARKETS_KEY, name])
    expected = _market_entry(path)
    if entry is None:
        text = _insert(text, [MARKETS_KEY], name, expected)
        added.append("marketplace " + name)
    else:
        found = json.loads(text[entry.value_start:entry.value_end])
        source = found.get("source") if isinstance(found, dict) else None
        is_directory = (
            isinstance(source, dict)
            and source.get("source") == "directory"
            and isinstance(source.get("path"), str)
        )
        if not is_directory:
            kept = True
        elif source["path"] != path:
            target = _find(text, [MARKETS_KEY, name, "source", "path"])
            text = (
                text[:target.value_start]
                + json.dumps(path, ensure_ascii=False)
                + text[target.value_end:]
            )
            added.append("marketplace {} path".format(name))

    text = _ensure_object(text, [PLUGINS_KEY])
    for plugin in plugins:
        key = "{}@{}".format(plugin, name)
        if _find(text, [PLUGINS_KEY, key]) is None:
            text = _insert(text, [PLUGINS_KEY], key, True)
            added.append(key)
        else:
            present.append(key)
    return MergeResult(text, added, kept, present)


# Auxiliaries  #################################################################
def _market_entry(path):
    return ("obj", [(
        "source",
        ("obj", [("source", "directory"), ("path", path)]),
    )])


def _skip_ws(text, i):
    while i < len(text) and text[i] in _WS:
        i += 1
    return i


def _string_end(text, i):
    """
    :return: the index after the string literal opening at ``i``
    """
    i += 1
    while text[i] != '"':
        i += 2 if text[i] == "\\" else 1
    return i + 1


def _value_end(text, i):
    """
    :return: the index after the JSON value starting at ``i``
    """
    char = text[i]
    if char == '"':
        return _string_end(text, i)
    if char in "{[":
        depth = 0
        while True:
            char = text[i]
            if char == '"':
                i = _string_end(text, i)
                continue
            if char in "{[":
                depth += 1
            elif char in "}]":
                depth -= 1
            i += 1
            if depth == 0:
                return i
    while i < len(text) and text[i] not in ",}]" + _WS:
        i += 1
    return i


def _members(text, start):
    """
    :param start: index of the object's ``{``
    :return: the object's members in order, and the index of its ``}``
    :rtype: tuple[list[_Member], int]
    """
    i = start + 1
    out = []
    while True:
        ws_start = i
        i = _skip_ws(text, i)
        if text[i] == "}":
            return out, i
        key_end = _string_end(text, i)
        key = json.loads(text[i:key_end])
        value_start = _skip_ws(text, _skip_ws(text, key_end) + 1)
        value_end = _value_end(text, value_start)
        out.append(_Member(key, ws_start, i, value_start, value_end))
        i = _skip_ws(text, value_end)
        if text[i] == ",":
            i += 1


def _root(text):
    return _skip_ws(text, 0)


def _find(text, keys):
    """
    :return: the member at the key chain below the root; the last of equal
            keys wins, as it does in a JSON parse; ``None`` if absent
    :rtype: _Member or None
    """
    start = _root(text)
    member = None
    for key in keys:
        if member is not None:
            start = member.value_start
        found = [m for m in _members(text, start)[0] if m.key == key]
        if not found:
            return None
        member = found[-1]
    return member


def _ensure_object(text, keys):
    if _find(text, keys) is None:
        text = _insert(text, keys[:-1], keys[-1], ("obj", []))
    return text


def _eol(text):
    return "\r\n" if "\r\n" in text else "\n"


def _unit(text):
    """
    :return: one level of indent: the root's first member's, else 2 spaces
    """
    members, _close = _members(text, _root(text))
    if members:
        gap = text[members[0].ws_start:members[0].key_start]
        if "\n" in gap and gap.rsplit("\n", 1)[1]:
            return gap.rsplit("\n", 1)[1]
    return "  "


def _line_indent(text, pos):
    start = text.rfind("\n", 0, pos) + 1
    end = start
    while end < len(text) and text[end] in " \t":
        end += 1
    return text[start:end]


def _render(value, indent, unit, eol, compact):
    """
    :param value: ``True``, a string, or ``("obj", [(key, value), ...])``
    :param indent: indent of the line the value starts on
    """
    if value is True:
        return "true"
    if isinstance(value, str):
        return json.dumps(value, ensure_ascii=False)
    items = [
        (json.dumps(k, ensure_ascii=False), v) for k, v in value[1]
    ]
    if compact:
        return "{" + ", ".join(
            "{}: {}".format(k, _render(v, indent, unit, eol, True))
            for k, v in items
        ) + "}"
    if not items:
        return "{}"
    inner = indent + unit
    body = ("," + eol).join(
        "{}{}: {}".format(inner, k, _render(v, inner, unit, eol, False))
        for k, v in items
    )
    return "{" + eol + body + eol + indent + "}"


def _insert(text, parent_keys, key, value):
    """
    insert ``key: value`` as the last member of the object at
    ``parent_keys`` (the root when empty), copying the layout of its
    previous member, or opening an empty object one unit in
    """
    unit, eol = _unit(text), _eol(text)
    parent = _find(text, parent_keys) if parent_keys else None
    start = parent.value_start if parent else _root(text)
    members, close = _members(text, start)
    key_text = json.dumps(key, ensure_ascii=False) + ": "
    if members:
        last = members[-1]
        gap = text[last.ws_start:last.key_start]
        compact = "\n" not in gap
        indent = "" if compact else gap.rsplit("\n", 1)[1]
        member = key_text + _render(value, indent, unit, eol, compact)
        return (
            text[:last.value_end] + "," + gap + member
            + text[last.value_end:]
        )
    if "\n" not in text:
        member = key_text + _render(value, "", unit, eol, True)
        return text[:start] + "{" + member + "}" + text[close + 1:]
    outer = _line_indent(text, parent.key_start) if parent else ""
    inner = outer + unit
    member = key_text + _render(value, inner, unit, eol, False)
    return (
        text[:start] + "{" + eol + inner + member + eol + outer + "}"
        + text[close + 1:]
    )
