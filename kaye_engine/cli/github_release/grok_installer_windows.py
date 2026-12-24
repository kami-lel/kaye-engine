"""
grok_installer_windows.py

define ``build_grok_windows_installer`` -- the Windows Grok Build installer
zip: ``install-grok.cmd`` at the root, the placing script under ``src/``
copied unchanged from the packaged templates, plus ``payload/``; run
``install-grok.cmd [--agents-window]``
"""

import shutil
import tempfile
import zipfile
from pathlib import Path

import kamilog
from kaye_engine.cli.dry_run import is_dry_run
from kaye_engine.cli.grok import LOGGER_GROK_NAME
from kaye_engine.deed import format_size, track

from .installer_stage import get_installer_template_path

__all__ = (
    "GROK_WINDOWS_TEMPLATE_ZIP_PATHS",
    "build_grok_windows_installer",
)

# logger  ######################################################################
logger = kamilog.getLogger(LOGGER_GROK_NAME)

# constants  ###################################################################
_INTERNAL_SCRIPT = "place-payload-into-grok-folder.ps1"
GROK_WINDOWS_TEMPLATE_ZIP_PATHS = {
    "install-grok.cmd": "install-grok.cmd",
    _INTERNAL_SCRIPT: "src/" + _INTERNAL_SCRIPT,
}


# Public API  ##################################################################
def build_grok_windows_installer(dest, write_payload):
    """
    write the Grok Windows installer zip to ``dest``

    the zip root holds ``install-grok.cmd``, ``src/`` with the internal
    script and ``payload/``, which ``write_payload`` fills; the scripts are
    copied byte for byte and carry no consumer name


    :param dest: the zip file to write, named by the caller; its folder
            must exist
    :type dest: Path-like
    :param write_payload: called with the empty ``payload`` folder it must
            fill, the Grok payload of Payload and placing
    :type write_payload: callable
    """
    dest = Path(dest)
    with track(logger).create_zip("installer", dest) as deed:
        deed.level = kamilog.DONE
        if is_dry_run():
            deed.stats = "size n/a"
            return

        with tempfile.TemporaryDirectory() as stage:
            stage = Path(stage)
            for name, zip_path in GROK_WINDOWS_TEMPLATE_ZIP_PATHS.items():
                target = stage / zip_path
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(get_installer_template_path(name), target)
            payload = stage / "payload"
            payload.mkdir()
            write_payload(payload)
            _write_zip(stage, dest)
        deed.stats = format_size(dest.stat().st_size)


# Auxiliaries  #################################################################
def _write_zip(root, dest):
    """
    archive every file under ``root`` at the zip root, scripts first
    """
    files = sorted(
        (p for p in root.rglob("*") if p.is_file()),
        key=lambda p: (p.parent != root, p.relative_to(root).as_posix()),
    )
    with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in files:
            archive.write(path, path.relative_to(root).as_posix())
