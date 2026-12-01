"""
tests/cli/settings_vectors_helper.py

helper: load ``settings-merge-vectors.json`` and turn a case into bytes, so
every implementer of the settings merge is held to the same vectors
"""

import json
from pathlib import Path

VECTORS = json.loads(
    (Path(__file__).parent / "settings-merge-vectors.json").read_text(
        encoding="utf-8"
    )
)
CASES = VECTORS["cases"]
CASE_IDS = [case["name"] for case in CASES]


def _join(lines, eol, final_eol):
    return eol.join(lines) + (eol if final_eol else "")


def input_bytes(case):
    """
    :return: the settings file the case starts from; ``None`` for absent
    :rtype: bytes or None
    """
    if case["input_lines"] is None:
        return None
    text = _join(case["input_lines"], case["eol"], case["final_eol"])
    return (("﻿" if case["bom"] else "") + text).encode("utf-8")


def input_text(case, path):
    return _fill(input_bytes(case), path)


def expected_bytes(case, path):
    """
    :param path: the installed marketplace folder, as the route writes it
    :return: the settings file the case must end as
    :rtype: bytes
    """
    final = case.get("expected_final_eol", case["final_eol"])
    if case["input_lines"] is None:
        final = True
    text = _join(case["expected_lines"], case["eol"], final)
    return _fill(
        (("﻿" if case["bom"] else "") + text).encode("utf-8"), path
    )


def _fill(data, path):
    if data is None:
        return None
    escaped = json.dumps(str(path), ensure_ascii=False)[1:-1]
    return data.replace(b"@PATH@", escaped.encode("utf-8"))


def vector_payload(folder, *, render_profile=None):
    """
    stand-in for ``generate_vs_code_payload``: marketplace ``mk`` with the
    plugins the vectors enable
    """
    folder = Path(folder)
    manifest = folder / "mk" / ".claude-plugin" / "marketplace.json"
    manifest.parent.mkdir(parents=True)
    manifest.write_text(
        json.dumps({
            "name": VECTORS["name"],
            "plugins": [{"name": p} for p in VECTORS["plugins"]],
        }),
        encoding="utf-8",
    )
    (folder / "CLAUDE.md").write_text("prompt\n", encoding="utf-8")
