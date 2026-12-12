"""
tests/cli/grok/grok_installer_linux_test.py

Unit Tests (using pytest) for:

build_grok_linux_installer, and install-grok.sh run under a temp HOME: the
header and mode, the embedded config scanner equal to its module, no
tomllib, every config vector byte for byte against place_grok_payload, the
window half, idempotence, and the refusals
"""

import io
import json
import os
import shutil
import subprocess
import tarfile
from pathlib import Path

import pytest

from kaye_engine.cli.dry_run import disable_dry_run
from kaye_engine.cli.github_release.grok_installer_linux import (
    GROK_LINUX_TEMPLATE_NAME,
    build_grok_linux_installer,
)
from kaye_engine.cli.github_release.installer_stage import (
    get_installer_template_path,
)
from kaye_engine.cli.grok.build import config_text
from kaye_engine.cli.grok.build.place import place_grok_payload

pytestmark = pytest.mark.skipif(
    shutil.which("bash") is None, reason="needs bash"
)

BOM = "﻿"
VECTORS = json.loads(
    (Path(__file__).parent.parent / "grok-config-merge-vectors.json")
    .read_text(encoding="utf-8")
)
PLUGINS = VECTORS["plugins"]
CASES = VECTORS["cases"]
CASE_IDS = [case["name"] for case in CASES]
_MARKER = b"\n# __PAYLOAD_BELOW__\n"


# auxiliaries  #################################################################
@pytest.fixture(autouse=True)
def _live():
    disable_dry_run()
    yield
    disable_dry_run()


def _write_payload(root, *, window=False, with_prompt=True):
    root.mkdir(parents=True, exist_ok=True)
    if with_prompt:
        (root / "AGENTS.md").write_text("prompt\n", encoding="utf-8")
    for name in PLUGINS:
        manifest = root / "plugins" / name / ".grok-plugin" / "plugin.json"
        manifest.parent.mkdir(parents=True)
        manifest.write_text(json.dumps({"name": name}), encoding="utf-8")
        skill = root / "plugins" / name / "skills" / "x" / "SKILL.md"
        skill.parent.mkdir(parents=True)
        skill.write_text("skill " + name, encoding="utf-8")
    if window:
        (root / "window").mkdir()
        (root / "window" / "user-rules.md").write_text(
            "rules\n", encoding="utf-8"
        )
        for name in PLUGINS:
            manifest = (
                root / "window" / "plugins" / name / ".cursor-plugin"
                / "plugin.json"
            )
            manifest.parent.mkdir(parents=True)
            manifest.write_text(json.dumps({"name": name}), encoding="utf-8")
    return root


def _join(lines, eol, final_eol, bom):
    if lines is None:
        return None
    text = eol.join(lines) + (eol if final_eol else "")
    return ((BOM if bom else "") + text).encode("utf-8")


def _tree(root):
    """
    :return: every file under ``root`` as relative path to bytes, backups
            left out since their names carry a timestamp
    """
    if not root.is_dir():
        return {}
    return {
        p.relative_to(root).as_posix(): p.read_bytes()
        for p in sorted(root.rglob("*"))
        if p.is_file() and not p.name.endswith(".bak")
    }


def _run(installer, home, *args):
    env = {"PATH": os.environ["PATH"], "HOME": str(home)}
    return subprocess.run(
        ["bash", str(installer), *args],
        env=env, capture_output=True, text=True, timeout=120,
    )


@pytest.fixture
def installer(tmp_path):
    path = tmp_path / "NAME.run"
    build_grok_linux_installer(
        path, lambda folder: _write_payload(folder, window=True)
    )
    return path


@pytest.fixture
def home(tmp_path):
    folder = tmp_path / "home"
    folder.mkdir()
    return folder


# Public API  ##################################################################
class TestHeader:

    def test_header_is_the_packaged_template_byte_for_byte(
        self, installer
    ):
        template = get_installer_template_path(
            GROK_LINUX_TEMPLATE_NAME
        ).read_bytes()

        assert installer.read_bytes().startswith(template)

    def test_header_ends_at_the_marker_after_exit(self):
        template = get_installer_template_path(
            GROK_LINUX_TEMPLATE_NAME
        ).read_bytes()

        assert template.endswith(_MARKER[1:])
        assert template.index(b"\nexit $?\n") < template.index(_MARKER[1:])

    def test_file_is_executable_mode_755(self, installer):
        assert installer.stat().st_mode & 0o777 == 0o755

    def test_tail_is_a_tar_gz_of_payload(self, installer):
        data = installer.read_bytes()
        archive = data[data.index(_MARKER) + len(_MARKER):]
        with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
            names = tar.getnames()

        assert names
        assert all(n == "payload" or n.startswith("payload/") for n in names)

    def test_template_has_no_tomllib_import(self):
        template = get_installer_template_path(
            GROK_LINUX_TEMPLATE_NAME
        ).read_text(encoding="utf-8")

        assert "import tomllib" not in template
        assert "from tomllib" not in template

    def test_embedded_config_scanner_equals_the_module(self):
        template = get_installer_template_path(
            GROK_LINUX_TEMPLATE_NAME
        ).read_text(encoding="utf-8")
        block = template.split("# >>> config_text\n")[1].split(
            "# <<< config_text"
        )[0]
        module = Path(config_text.__file__).read_text(encoding="utf-8")
        body = module[module.index('__all__ = ("ConfigResult"'):]

        assert block.rstrip("\n") == body.rstrip("\n")


class TestContent:

    @pytest.mark.parametrize("case", CASES, ids=CASE_IDS)
    def test_vector_matches_place_grok_payload(
        self, case, installer, home, tmp_path
    ):
        raw = _join(
            case["input_lines"], case["eol"], case["final_eol"], case["bom"]
        )
        ref_grok = tmp_path / "ref-grok"
        if raw is not None:
            (home / ".grok").mkdir()
            (home / ".grok" / "config.toml").write_bytes(raw)
            ref_grok.mkdir()
            (ref_grok / "config.toml").write_bytes(raw)

        result = _run(installer, home)
        place_grok_payload(
            _write_payload(tmp_path / "ref-payload"), ref_grok,
            claude_folder=tmp_path / "no-claude",
        )

        assert result.returncode == 0, result.stderr
        assert _tree(home / ".grok") == _tree(ref_grok)

    def test_window_half_matches_place_grok_payload(
        self, installer, home, tmp_path
    ):
        result = _run(installer, home, "--agents-window")
        place_grok_payload(
            _write_payload(tmp_path / "ref-payload", window=True),
            tmp_path / "ref-grok",
            cursor_folder=tmp_path / "ref-cursor",
            claude_folder=tmp_path / "no-claude",
        )

        assert result.returncode == 0, result.stderr
        assert _tree(home / ".grok") == _tree(tmp_path / "ref-grok")
        assert _tree(home / ".cursor") == _tree(tmp_path / "ref-cursor")

    def test_second_run_changes_nothing_and_makes_no_backup(
        self, installer, home
    ):
        _run(installer, home)
        first = _tree(home / ".grok")

        result = _run(installer, home)

        assert result.returncode == 0, result.stderr
        assert _tree(home / ".grok") == first
        assert not list((home / ".grok").glob("*.bak"))

    def test_argument_other_than_agents_window_is_refused(
        self, installer, home
    ):
        result = _run(installer, home, "--bogus")

        assert result.returncode != 0
        assert "takes at most --agents-window" in result.stderr
        assert not (home / ".grok").exists()

    def test_payload_without_prompt_refuses_and_writes_nothing(
        self, tmp_path, home
    ):
        bad = tmp_path / "bad.run"
        build_grok_linux_installer(
            bad, lambda folder: _write_payload(folder, with_prompt=False)
        )

        result = _run(bad, home)

        assert result.returncode != 0
        assert "payload has no AGENTS.md" in result.stderr
        assert not (home / ".grok").exists()
