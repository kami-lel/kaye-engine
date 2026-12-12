"""
tests/cli/grok/grok_installer_windows_test.py

Unit Tests (using pytest) for:

build_grok_windows_installer: the zip shape, the script text checks, and
the golden vectors run through PowerShell, skipped with a reason where no
PowerShell exists
"""

import shutil
import subprocess
import zipfile
from pathlib import Path

import pytest

from kaye_engine.cli.dry_run import disable_dry_run
from kaye_engine.cli.github_release.grok_installer_windows import (
    GROK_WINDOWS_TEMPLATE_ZIP_PATHS,
    build_grok_windows_installer,
)
from kaye_engine.cli.github_release.installer_stage import (
    get_installer_template_path,
)
from kaye_engine.cli.grok.build.place import place_grok_payload

from tests.cli.grok.grok_installer_linux_test import (
    CASE_IDS,
    CASES,
    _join,
    _tree,
    _write_payload,
)

POWERSHELL = shutil.which("pwsh") or shutil.which("powershell")
SCRIPT = "place-payload-into-grok-folder.ps1"
LAUNCHER = "install-grok.cmd"


# auxiliaries  #################################################################
@pytest.fixture(autouse=True)
def _live():
    disable_dry_run()
    yield
    disable_dry_run()


def _build(tmp_path, *, window=True):
    dest = tmp_path / "installer.zip"
    build_grok_windows_installer(
        dest, lambda folder: _write_payload(folder, window=window)
    )
    return dest


def _extract(zip_path, folder):
    with zipfile.ZipFile(zip_path) as archive:
        archive.extractall(folder)
    return folder


def _script_text():
    return get_installer_template_path(SCRIPT).read_text(encoding="utf-8")


class TestHeader:

    def test_zip_root_holds_launcher_script_and_payload(self, tmp_path):
        names = zipfile.ZipFile(_build(tmp_path)).namelist()

        assert LAUNCHER in names
        assert "src/" + SCRIPT in names
        assert "payload/AGENTS.md" in names
        assert "payload/plugins/p1/.grok-plugin/plugin.json" in names

    def test_zip_scripts_are_the_packaged_templates(self, tmp_path):
        zip_path = _build(tmp_path)
        with zipfile.ZipFile(zip_path) as archive:
            for name, zip_name in GROK_WINDOWS_TEMPLATE_ZIP_PATHS.items():
                packaged = get_installer_template_path(name).read_bytes()
                assert archive.read(zip_name) == packaged

    def test_launcher_passes_only_agents_window(self):
        text = get_installer_template_path(LAUNCHER).read_text(
            encoding="utf-8"
        )

        assert "-AgentsWindow" in text
        assert "--agents-window" in text
        assert SCRIPT in text

    def test_script_is_ascii_only(self):
        raw = get_installer_template_path(SCRIPT).read_bytes()

        raw.decode("ascii")

    def test_script_has_no_tomllib(self):
        text = _script_text()

        assert "tomllib" not in text

    def test_script_declares_the_agents_window_switch(self):
        assert "param([switch]$AgentsWindow)" in _script_text()

    def test_script_holds_the_config_scanner_and_its_regexes(self):
        text = _script_text()

        for name in ("Merge-ConfigText", "Read-StringArray", "Add-Names"):
            assert "function " + name in text
        assert "(?m)^[ \\t]*\\[plugins\\]" in text
        assert "(?m)^[ \\t]*enabled[ \\t]*=[ \\t]*" in text
        assert "(?m)^[ \\t]*disabled[ \\t]*=[ \\t]*" in text


class TestContent:

    @pytest.mark.skipif(
        POWERSHELL is None,
        reason="vector run skipped: no PowerShell on this machine",
    )
    @pytest.mark.parametrize("case", CASES, ids=CASE_IDS)
    def test_vector_matches_place_grok_payload(self, case, tmp_path):
        zip_path = _build(tmp_path, window=False)
        root = _extract(zip_path, tmp_path / "unzipped")
        home = tmp_path / "home"
        home.mkdir()
        raw = _join(
            case["input_lines"], case["eol"], case["final_eol"], case["bom"]
        )
        ref_grok = tmp_path / "ref-grok"
        if raw is not None:
            (home / ".grok").mkdir()
            (home / ".grok" / "config.toml").write_bytes(raw)
            ref_grok.mkdir()
            (ref_grok / "config.toml").write_bytes(raw)
        env = {"USERPROFILE": str(home), "PATH": ""}

        result = subprocess.run(
            [POWERSHELL, "-NoProfile", "-ExecutionPolicy", "Bypass",
             "-File", str(root / "src" / SCRIPT)],
            env=env, capture_output=True, text=True, timeout=300,
        )
        place_grok_payload(
            _write_payload(tmp_path / "ref-payload"), ref_grok,
            claude_folder=tmp_path / "no-claude",
        )

        assert result.returncode == 0, result.stdout + result.stderr
        assert _tree(home / ".grok") == _tree(ref_grok)

