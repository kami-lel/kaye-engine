"""
settings_text_test.py

Unit Tests (using pytest) for:

merge_settings_text, driven by tests/cli/settings-merge-vectors.json
"""

import json

import pytest

from kaye_engine.cli.claude.vs_code.settings_text import merge_settings_text

from tests.cli.settings_vectors_helper import (
    CASE_IDS,
    CASES,
    VECTORS,
    expected_bytes,
    input_bytes,
)

PATH = "/home/u/.claude/mk"


@pytest.mark.parametrize("case", CASES, ids=CASE_IDS)
def test_vector(case):
    raw = input_bytes(case)
    text = "" if raw is None else raw.decode("utf-8").lstrip("\ufeff")
    text = text.replace("@PATH@", PATH)
    want = expected_bytes(case, PATH).decode("utf-8").lstrip("\ufeff")

    result = merge_settings_text(
        text, VECTORS["name"], VECTORS["plugins"], PATH
    )

    assert result.text == want
    json.loads(result.text)


class TestResult:

    def test_complete_text_adds_nothing(_):
        case = next(c for c in CASES if c["name"].startswith("complete"))
        text = input_bytes(case).decode("utf-8").replace("@PATH@", PATH)

        result = merge_settings_text(text, "mk", ["p1", "p2"], PATH)

        assert result.added == [] and result.text == text
        assert result.present == ["p1@mk", "p2@mk"]

    def test_foreign_entry_is_reported_kept(_):
        text = '{"extraKnownMarketplaces": {"mk": {"source": 1}}}'

        result = merge_settings_text(text, "mk", ["p1"], PATH)

        assert result.kept and "marketplace mk" not in result.added
