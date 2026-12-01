#!/usr/bin/env bash
# install.sh: put the Claude Code prompt structure into $HOME/.claude and
# enable its plugins in VS Code. Self-extracting: this header is followed by
# a tar.gz of payload/. Follows docs/installer-algorithm-doc.md (Claude VS
# Code Plugin); takes no argument and reads no setting. Run: bash NAME.run

set -eu

fail() {
    echo "ERROR: $*" >&2
    exit 1
}

# the JSON work of steps 1 and 4: "check" validates every input, "merge"
# adds the missing settings.json keys
read -r -d '' PY <<'PYTHON' || true
import json
import os
import sys
import uuid
from collections import namedtuple

mode, manifest_path, market, settings_path, market_folder = sys.argv[1:6]


def fail(message):
    print("ERROR: " + message, file=sys.stderr)
    sys.exit(1)


def load(path):
    try:
        with open(path, encoding="utf-8-sig") as handle:
            return json.load(handle)
    except (OSError, ValueError) as err:
        fail("{} is not valid JSON: {}".format(path, err))


# settings_text.py, verbatim: tests/cli/github_release_installer_linux_test.py
# keeps this block equal to the module
# >>> settings_text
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
# <<< settings_text


def read_settings(path):
    """text without BOM, whether it had one; fails on invalid input"""
    if not os.path.isfile(path):
        return "", False
    try:
        with open(path, "rb") as handle:
            text = handle.read().decode("utf-8")
    except (OSError, ValueError) as err:
        fail("{} is not valid JSON: {}".format(path, err))
    bom = text.startswith("\ufeff")
    text = text[1:] if bom else text
    if not text.strip():
        return "", bom
    try:
        settings = json.loads(text)
    except ValueError as err:
        fail("{} is not valid JSON: {}".format(path, err))
    if not isinstance(settings, dict) or not all(
        isinstance(settings.get(key, {}), dict)
        for key in (MARKETS_KEY, PLUGINS_KEY)
    ):
        fail("settings.json has a key of the wrong type")
    return text, bom


manifest = load(manifest_path)
name = manifest.get("name") if isinstance(manifest, dict) else None
plugins = manifest.get("plugins") if isinstance(manifest, dict) else None
if not isinstance(name, str) or not isinstance(plugins, list):
    fail("{} lacks a name or a plugins list".format(manifest_path))
if name != market:
    fail("marketplace name differs from its folder name")
names = [p.get("name") if isinstance(p, dict) else None for p in plugins]
if not names or not all(isinstance(n, str) and n for n in names):
    fail("marketplace lists no plugin, or one has no name")

text, bom = read_settings(settings_path)
if mode == "check":
    sys.exit(0)

folder = os.path.realpath(market_folder)
result = merge_settings_text(text, name, names, folder)
if result.kept:
    print("settings.json: kept existing marketplace " + name)
if not result.added:
    print("settings.json: unchanged")
    sys.exit(0)
try:
    check = json.loads(result.text)
except ValueError:
    fail("settings.json merge produced a wrong result, nothing written")
if not all(
    "{}@{}".format(n, name) in check.get(PLUGINS_KEY, {}) for n in names
):
    fail("settings.json merge produced a wrong result, nothing written")
data = (("\ufeff" if bom else "") + result.text).encode("utf-8")
tmp = "{}.tmp-{}".format(settings_path, uuid.uuid4().hex[:8])
try:
    with open(tmp, "wb") as handle:
        handle.write(data)
    os.replace(tmp, settings_path)
except OSError as err:
    if os.path.exists(tmp):
        os.unlink(tmp)
    fail("could not write {}: {}".format(settings_path, err))
print("settings.json: added " + ", ".join(result.added))
PYTHON

place() {
    P=$1
    C=$2

    # 0 locate
    count=0
    M=
    for dir in "$P"/*/; do
        if [ -f "${dir}.claude-plugin/marketplace.json" ]; then
            count=$((count + 1))
            M=$(basename "$dir")
        fi
    done
    [ "$count" -eq 1 ] || fail "expected exactly 1 marketplace folder in payload"

    # 1 preflight: no write before every check passes
    [ -f "$P/CLAUDE.md" ] || fail "payload has no CLAUDE.md"
    python3 -c "$PY" check "$P/$M/.claude-plugin/marketplace.json" "$M" \
        "$C/settings.json" "$C/$M" || exit 1
    mkdir -p "$C"

    # 2 CLAUDE.md
    if [ ! -e "$C/CLAUDE.md" ]; then
        cp "$P/CLAUDE.md" "$C/CLAUDE.md"
        echo "CLAUDE.md: created"
    elif ! cmp -s "$C/CLAUDE.md" "$P/CLAUDE.md"; then
        stamp=$(date +%Y%m%d%H%M%S)
        bak="$C/CLAUDE.md.$stamp.bak"
        n=1
        while [ -e "$bak" ]; do
            n=$((n + 1))
            bak="$C/CLAUDE.md.$stamp-$n.bak"
        done
        cp -p "$C/CLAUDE.md" "$bak"
        t="$C/CLAUDE.md.tmp-$$"
        cp "$P/CLAUDE.md" "$t"
        mv -f "$t" "$C/CLAUDE.md"
        echo "CLAUDE.md: replaced, backup $(basename "$bak")"
    else
        echo "CLAUDE.md: unchanged"
    fi

    # 3 marketplace swap
    if [ -d "$C/$M" ] && diff -r "$P/$M" "$C/$M" > /dev/null 2>&1; then
        echo "$M/: unchanged"
    else
        token="$RANDOM"
        new="$C/$M.n-$token"
        old="$C/$M.o-$token"
        cp -a "$P/$M" "$new" || {
            rm -rf "$new"
            fail "could not replace marketplace folder"
        }
        if [ -e "$C/$M" ]; then
            mv "$C/$M" "$old" || {
                rm -rf "$new"
                fail "could not replace marketplace folder"
            }
        fi
        if ! mv "$new" "$C/$M"; then
            [ ! -e "$old" ] || mv "$old" "$C/$M"
            rm -rf "$new"
            fail "could not replace marketplace folder"
        fi
        rm -rf "$old" || echo "warning: could not delete $M.o-$token," \
            "remove it later" >&2
        echo "$M/: replaced"
    fi

    # 4 settings.json: text edit, see Settings Merge
    python3 -c "$PY" merge "$P/$M/.claude-plugin/marketplace.json" "$M" \
        "$C/settings.json" "$C/$M" || {
        echo "ERROR: settings.json not updated: CLAUDE.md and $M are" \
            "placed, a rerun is safe" >&2
        exit 1
    }

    # 5 done
    echo "restart VS Code"
}

main() {
    [ "$#" -eq 0 ] || fail "takes no argument"
    command -v python3 > /dev/null 2>&1 || fail "python3 is required"
    [ -n "${HOME:-}" ] || fail "HOME is not set"
    tmp=$(mktemp -d) || fail "could not create a temp folder"
    trap 'rm -rf "$tmp"' EXIT
    start=$(awk '/^# __PAYLOAD_BELOW__$/ { print NR + 1; exit }' "$0")
    tail -n +"$start" "$0" | tar -xzf - --no-same-owner -C "$tmp" \
        || fail "could not unpack the payload"
    place "$tmp/payload" "$HOME/.claude"
}

main "$@"
exit $?
# __PAYLOAD_BELOW__
