"""
tests/cli/grok/config_text_test.py

Unit Tests (using pytest) for:

merge_config_text, driven by tests/cli/grok-config-merge-vectors.json;
each edit is parsed by tomllib before and after
"""

import json
import tomllib
from pathlib import Path

import pytest

from kaye_engine.cli.grok.build.config_text import merge_config_text

BOM = "﻿"
VECTORS = json.loads(
    (Path(__file__).parent.parent / "grok-config-merge-vectors.json")
    .read_text(encoding="utf-8")
)
CASES = VECTORS["cases"]
CASE_IDS = [case["name"] for case in CASES]
PLUGINS = VECTORS["plugins"]
MANUAL_LINES = ["[plugins]", 'enabled = ["p1", "p2"]']


def _toml(text):
    """
    :return: the parsed document, BOM skipped as a TOML reader does
    """
    return tomllib.loads(text[len(BOM):] if text.startswith(BOM) else text)


def _join(lines, eol, final_eol, bom):
    """
    :return: the file text for ``lines``; ``None`` for absent
    """
    if lines is None:
        return None
    text = eol.join(lines) + (eol if final_eol else "")
    return (BOM if bom else "") + text


class TestHeader:

    @pytest.mark.parametrize("case", CASES, ids=CASE_IDS)
    def test_vector(self, case):
        raw = _join(
            case["input_lines"], case["eol"], case["final_eol"], case["bom"]
        )
        want = _join(
            case["expected_lines"], case["eol"],
            case["expected_final_eol"], case["bom"],
        )
        if raw is not None and case["outcome"] != "manual":
            _toml(raw)

        result = merge_config_text(raw or "", PLUGINS)

        assert result.text == want
        assert result.outcome == case["outcome"]
        assert result.warned == case.get("warned", [])
        if case["outcome"] == "manual":
            assert result.lines == MANUAL_LINES
            return
        assert result.lines == []
        enabled = _toml(result.text)["plugins"]["enabled"]
        assert set(PLUGINS) - set(result.warned) <= set(enabled)

    @pytest.mark.parametrize("case", CASES, ids=CASE_IDS)
    def test_second_run_unchanged(self, case):
        raw = _join(
            case["input_lines"], case["eol"], case["final_eol"], case["bom"]
        )
        first = merge_config_text(raw or "", PLUGINS)
        if first.outcome != "edit":
            pytest.skip("only edits repeat")

        second = merge_config_text(first.text, PLUGINS)

        assert second.outcome == "unchanged"
        assert second.text == first.text
