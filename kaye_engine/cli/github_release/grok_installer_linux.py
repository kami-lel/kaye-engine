"""
grok_installer_linux.py

define ``build_grok_linux_installer`` -- the Linux Grok Build installer, one
self-extracting file: the static ``install-grok.sh`` header copied unchanged,
then a tar.gz of ``payload/``; run as ``bash NAME.run [--agents-window]``
"""

import io
import tarfile
import tempfile
from pathlib import Path

import kamilog
from kaye_engine.cli.dry_run import is_dry_run
from kaye_engine.cli.grok import LOGGER_GROK_NAME
from kaye_engine.deed import format_size, track

from .installer_linux import _pack_payload
from .installer_stage import get_installer_template_path

__all__ = ("GROK_LINUX_TEMPLATE_NAME", "build_grok_linux_installer")

# logger  ######################################################################
logger = kamilog.getLogger(LOGGER_GROK_NAME)

# constants  ###################################################################
GROK_LINUX_TEMPLATE_NAME = "install-grok.sh"

_EXECUTABLE_MODE = 0o755


# Public API  ##################################################################
def build_grok_linux_installer(dest, write_payload):
    """
    write the Grok Linux installer to ``dest``, mode 755

    the file is the ``install-grok.sh`` template bytes, which end at a marker
    line and an ``exit``, followed by the gzip tar of ``payload/``; the
    payload comes from ``write_payload``, so the caller decides what it holds


    :param dest: the file to write, named by the caller; its folder must
            exist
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

        header = get_installer_template_path(
            GROK_LINUX_TEMPLATE_NAME
        ).read_bytes()
        with tempfile.TemporaryDirectory() as stage:
            payload = Path(stage) / "payload"
            payload.mkdir()
            write_payload(payload)
            archive = _pack_payload(payload)
        dest.write_bytes(header + archive)
        dest.chmod(_EXECUTABLE_MODE)
        deed.stats = format_size(dest.stat().st_size)
