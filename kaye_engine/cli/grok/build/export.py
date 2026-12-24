"""
export.py

define ``export_grok_build`` -- the command's entry: stage 1
(:func:`generate_grok_payload`) into a temp folder, then stage 2
(:func:`place_grok_payload`) into the Grok and Cursor folders
"""

import tempfile
from pathlib import Path

import kamilog
from kaye_engine.badge import TMP_BADGE
from kaye_engine.cli.dry_run import live_run
from kaye_engine.cli.grok import LOGGER_GROK_NAME
from kaye_engine.deed import tmp_deeds, tmp_roots

from .payload import generate_grok_payload
from .place import place_grok_payload

__all__ = ("export_grok_build",)

# logger  ######################################################################
logger = kamilog.getLogger(LOGGER_GROK_NAME)


# entry point  #################################################################
def export_grok_build(grok_folder, cursor_folder=None, *, render_profile=None):
    """
    build the payload in a temp folder, then place it

    stage 1 is always live, even under a dry run, so stage 2 reports its
    true verdict; stage 2 writes only when the run is live

    :param grok_folder: destination Grok folder
    :type grok_folder: Path-like
    :param cursor_folder: destination Cursor folder for the Agents Window
            half; ``None`` leaves it out
    :type cursor_folder: Path-like or None
    :param render_profile: render options forwarded to stage 1
    :type render_profile: RenderProfile, optional
    :return: path to the Grok folder
    :rtype: Path
    """
    with tempfile.TemporaryDirectory(prefix="kaye-grok-payload-") as tmp:
        logger.enter("build payload in tmp  [<tmp> = {}]".format(tmp))
        with live_run():
            with tmp_deeds(tmp):
                generate_grok_payload(tmp, render_profile=render_profile)
            built = sum(1 for p in Path(tmp).rglob("*") if p.is_file())
            logger.info(
                "build payload ({} files)".format(built), badges=TMP_BADGE
            )

        logger.enter("publish payload into " + str(grok_folder))
        with tmp_roots(tmp):
            return place_grok_payload(tmp, grok_folder, cursor_folder)
