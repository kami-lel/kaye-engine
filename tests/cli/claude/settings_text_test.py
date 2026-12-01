"""
settings_text_test.py

Unit Tests (using pytest) for:

merge_settings_text, driven by tests/cli/settings-merge-vectors.json
"""

import json
from pathlib import Path

import pytest

from kaye_engine.cli.claude.vs_code.settings_text import merge_settings_text

PATH = "/home/u/.claude/mk"
_VECTORS = json.loads(
    (Path(__file__).parent.parent / "settings-merge-vectors.json").read_text(
        encoding="utf-8"
    )
)


def _join(lines, eol, final_eol):
    return eol.join(lines) + (eol if final_eol else "")


@pytest.mark.parametrize(
    "case", _VECTORS["cases"], ids=[c["name"] for c in _VECTORS["cases"]]
)
def test_vector(case):
    eol = case["eol"]
    if case["input_lines"] is None:
        text = ""
    else:
        text = _join(case["input_lines"], eol, case["final_eol"])
    final = case.get("expected_final_eol", case["final_eol"])
    if case["input_lines"] is None:
        final = True
    expected = _join(case["expected_lines"], eol, final)

    result = merge_settings_text(
        text, _VECTORS["name"], _VECTORS["plugins"], PATH
    )

    assert result.text == expected.replace("@PATH@", PATH)
    json.loads(result.text)


class TestResult:

    def test_complete_text_adds_nothing(_):
        case = next(
            c for c in _VECTORS["cases"] if c["name"].startswith("complete")
        )
        text = _join(case["input_lines"], "\n", True).replace("@PATH@", PATH)

        result = merge_settings_text(text, "mk", ["p1", "p2"], PATH)

        assert result.added == [] and result.text == text
        assert result.present == ["p1@mk", "p2@mk"]

    def test_foreign_entry_is_reported_kept(_):
        text = '{"extraKnownMarketplaces": {"mk": {"source": 1}}}'

        result = merge_settings_text(text, "mk", ["p1"], PATH)

        assert result.kept and "marketplace mk" not in result.added
