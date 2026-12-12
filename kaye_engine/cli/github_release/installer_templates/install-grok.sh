#!/usr/bin/env bash
# install-grok.sh: put the Grok prompt and plugins into $GROK_HOME (default
# $HOME/.grok) and, with --agents-window, the Agents Window plugins into
# $HOME/.cursor. Self-extracting: this header is followed by a tar.gz of
# payload/. Follows the Grok Build section of docs/installer-algorithm-doc.md;
# the only argument is --agents-window. Run: bash NAME.run [--agents-window]

set -eu

fail() {
    echo "ERROR: $*" >&2
    exit 1
}

# the work that needs a parser: "list" names the plugin folders, "check"
# reads config.toml, "merge" edits it as text, "clash" reads the Claude
# prompt against the Grok config; python3 only, no tomllib
read -r -d '' PY <<'PYTHON' || true
import json
import os
import re
import sys
import uuid
from collections import namedtuple

mode = sys.argv[1]
PLUGIN_NAME = re.compile(r"[A-Za-z0-9._-]+")
COMPAT_HEADER = re.compile(
    r"^[ \t]*\[compat\.claude\][ \t]*(?:#[^\r\n]*)?(?=\r?$)", re.M
)
TABLE = re.compile(r"^[ \t]*\[", re.M)
AGENTS_OFF = re.compile(r"^[ \t]*agents[ \t]*=[ \t]*false\b", re.M)


def fail(message):
    print("ERROR: " + message, file=sys.stderr)
    sys.exit(1)


def read_text(path):
    """text with a leading BOM kept; blank when absent"""
    if not os.path.isfile(path):
        return ""
    try:
        with open(path, "rb") as handle:
            return handle.read().decode("utf-8")
    except (OSError, ValueError) as err:
        fail("{} is not readable: {}".format(path, err))


def write_text(path, text):
    tmp = "{}.tmp-{}".format(path, uuid.uuid4().hex[:8])
    try:
        with open(tmp, "wb") as handle:
            handle.write(text.encode("utf-8"))
        os.replace(tmp, path)
    except OSError as err:
        if os.path.exists(tmp):
            os.unlink(tmp)
        fail("could not write {}: {}".format(path, err))


def compat_agents_off(text):
    head = COMPAT_HEADER.search(text)
    if head is None:
        return False
    nxt = TABLE.search(text, head.end())
    end = nxt.start() if nxt else len(text)
    return AGENTS_OFF.search(text, head.end(), end) is not None


# config_text.py, verbatim: tests/cli/grok/grok_installer_linux_test.py
# keeps this block equal to the module
# >>> config_text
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
# <<< config_text

if mode == "list":
    root, manifest = sys.argv[2], sys.argv[3]
    names = []
    if os.path.isdir(root):
        for folder in sorted(os.listdir(root)):
            path = os.path.join(root, folder)
            if not os.path.isdir(path):
                continue
            found = os.path.join(path, manifest)
            if not os.path.isfile(found):
                fail("{} has no {}".format(path, manifest))
            try:
                with open(found, encoding="utf-8-sig") as handle:
                    data = json.load(handle)
            except (OSError, ValueError) as err:
                fail("{} is not valid JSON: {}".format(found, err))
            if not isinstance(data, dict) or data.get("name") != folder:
                fail("{} name differs from its folder name".format(found))
            if not PLUGIN_NAME.fullmatch(folder):
                fail("plugin name {} has a character config.toml cannot "
                     "hold".format(folder))
            names.append(folder)
    print("\n".join(names))
    sys.exit(0)

if mode == "check":
    read_text(sys.argv[2])
    sys.exit(0)

if mode == "merge":
    path = sys.argv[2]
    names = [n for n in sys.argv[3].split(",") if n]
    result = merge_config_text(read_text(path), names)
    for name in result.warned:
        print("warning: config.toml: {} left off, listed in disabled".format(
            name), file=sys.stderr)
    if result.outcome == "manual":
        print("warning: config.toml: a shape the edit does not touch, add "
              "by hand:", file=sys.stderr)
        for line in result.lines:
            print("    " + line, file=sys.stderr)
    elif result.outcome == "unchanged":
        print("config.toml: unchanged")
    else:
        for name in result.added:
            print("config.toml: enable " + name)
        write_text(path, result.text)
    sys.exit(0)

if mode == "clash":
    config, claude_md = sys.argv[2], sys.argv[3]
    if os.path.isfile(claude_md) and not compat_agents_off(read_text(config)):
        print("warning: Grok also loads {}: add these 2 lines to {}".format(
            claude_md, config), file=sys.stderr)
        print("warning:     [compat.claude]", file=sys.stderr)
        print("warning:     agents = false", file=sys.stderr)
    sys.exit(0)
PYTHON

# copy a file: created, kept when equal, else backed up and replaced
place_file() {
    src=$1
    dest=$2
    base=$(basename "$dest")
    if [ ! -e "$dest" ]; then
        cp "$src" "$dest"
        echo "$base: created"
    elif ! cmp -s "$dest" "$src"; then
        stamp=$(date +%Y%m%d%H%M%S)
        bak="$dest.$stamp.bak"
        n=1
        while [ -e "$bak" ]; do
            n=$((n + 1))
            bak="$dest.$stamp-$n.bak"
        done
        cp -p "$dest" "$bak"
        t="$dest.tmp-$$"
        cp "$src" "$t"
        mv -f "$t" "$dest"
        echo "$base: replaced, backup $(basename "$bak")"
    else
        echo "$base: unchanged"
    fi
}

# swap a plugin folder: equal trees are kept, else the copy replaces it
swap_folder() {
    src=$1
    dest=$2
    base=$(basename "$dest")
    if [ -d "$dest" ] && diff -r "$src" "$dest" > /dev/null 2>&1; then
        echo "$base/: unchanged"
        return
    fi
    token="$RANDOM"
    new="$dest.n-$token"
    old="$dest.o-$token"
    cp -a "$src" "$new" || {
        rm -rf "$new"
        fail "could not replace plugin folder"
    }
    if [ -e "$dest" ]; then
        mv "$dest" "$old" || {
            rm -rf "$new"
            fail "could not replace plugin folder"
        }
    fi
    if ! mv "$new" "$dest"; then
        [ ! -e "$old" ] || mv "$old" "$dest"
        rm -rf "$new"
        fail "could not replace plugin folder"
    fi
    rm -rf "$old" || echo "warning: could not delete $base.o-$token," \
        "remove it later" >&2
    echo "$base/: replaced"
}

place() {
    P=$1
    G=$2
    C=$3
    window=$4

    # 0 locate, 1 preflight: no write before every check passes
    [ -f "$P/AGENTS.md" ] || fail "payload has no AGENTS.md"
    names=$(python3 -c "$PY" list "$P/plugins" ".grok-plugin/plugin.json") \
        || exit 1
    [ -n "$names" ] || fail "payload lists no terminal plugin"
    if [ "$window" = 1 ]; then
        [ -f "$P/window/user-rules.md" ] \
            || fail "payload has no window/user-rules.md"
        window_names=$(python3 -c "$PY" list "$P/window/plugins" \
            ".cursor-plugin/plugin.json") || exit 1
        [ -n "$window_names" ] || fail "payload lists no Agents Window plugin"
    fi
    python3 -c "$PY" check "$G/config.toml" || exit 1
    mkdir -p "$G"

    # 2 AGENTS.md
    place_file "$P/AGENTS.md" "$G/AGENTS.md"

    # 3 each plugin folder
    mkdir -p "$G/plugins"
    while IFS= read -r n; do
        swap_folder "$P/plugins/$n" "$G/plugins/$n"
    done <<LIST
$names
LIST

    # 4 config.toml: text edit, see Config Edit
    csv=$(printf '%s' "$names" | tr '\n' ',')
    python3 -c "$PY" merge "$G/config.toml" "$csv" || exit 1

    # 5 Agents Window half, only with --agents-window
    if [ "$window" = 1 ]; then
        mkdir -p "$C/plugins/local"
        while IFS= read -r n; do
            swap_folder "$P/window/plugins/$n" "$C/plugins/local/$n"
        done <<LIST
$window_names
LIST
        place_file "$P/window/user-rules.md" "$G/kaye-user-rules.md"
        echo "paste kaye-user-rules.md into Customize, Rules in the Agents" \
            "Window"
    fi

    # 6 clash with ~/.claude/CLAUDE.md
    python3 -c "$PY" clash "$G/config.toml" "$HOME/.claude/CLAUDE.md" \
        || exit 1
}

main() {
    window=0
    if [ "$#" -eq 1 ] && [ "$1" = "--agents-window" ]; then
        window=1
    elif [ "$#" -ne 0 ]; then
        fail "takes at most --agents-window"
    fi
    command -v python3 > /dev/null 2>&1 || fail "python3 is required"
    [ -n "${HOME:-}" ] || fail "HOME is not set"
    grok_home=${GROK_HOME:-$HOME/.grok}
    cursor_home=$HOME/.cursor
    tmp=$(mktemp -d) || fail "could not create a temp folder"
    trap 'rm -rf "$tmp"' EXIT
    start=$(awk '/^# __PAYLOAD_BELOW__$/ { print NR + 1; exit }' "$0")
    tail -n +"$start" "$0" | tar -xzf - --no-same-owner -C "$tmp" \
        || fail "could not unpack the payload"
    place "$tmp/payload" "$grok_home" "$cursor_home" "$window"
}

main "$@"
exit $?
# __PAYLOAD_BELOW__
