"""
payload.py

define ``generate_grok_payload`` -- stage 1 of ``grok build``: write the
prompt and plugins of both Grok clients into any folder, knowing nothing
of ``~/.grok`` or ``~/.cursor``
"""

from pathlib import Path

import kamilog
from kaye_engine.cli import DEFAULT_SPARSENESS
from kaye_engine.cli.file_write import write_text_if_changed
from kaye_engine.cli.grok import LOGGER_GROK_NAME
from kaye_engine.cli.grok.platform import GROK_PLATFORM
from kaye_engine.cli.grok.user_prompt.export import (
    generate_grok_user_system_prompt,
)
from kaye_engine.cli.grok.window_platform import GROK_WINDOW_PLATFORM
from kaye_engine.cli.plugin_platform.export import export_plugins_as_folders
from kaye_engine.deed import track
from kaye_engine.prompt.blueprint.render_profile import RenderProfile
from kaye_engine.prompt.blueprint.render_profile_registry import (
    render_profile_registry,
)

__all__ = ("generate_grok_payload",)

# logger  ######################################################################
logger = kamilog.getLogger(LOGGER_GROK_NAME)


# Public API  ##################################################################
def generate_grok_payload(payload_folder, *, render_profile=None):
    """
    write the payload into ``payload_folder``, in the shape of the Payload
    section of ``docs/installer-algorithm-doc.md``: ``AGENTS.md`` and
    ``plugins/`` rendered for the ``grok`` surface, ``window/user-rules.md``
    and ``window/plugins/`` for ``grok-window``; both prompts are the merged
    Coder exportable

    :param payload_folder: folder to fill; created when missing
    :type payload_folder: Path-like
    :param render_profile: render options merged over each surface's
            profile; default: comment shown, ``DEFAULT_SPARSENESS``
    :type render_profile: RenderProfile, optional
    :return: the payload folder
    :rtype: Path
    """
    payload = Path(payload_folder)
    if render_profile is None:
        render_profile = RenderProfile(
            show_comment=True, sparseness=DEFAULT_SPARSENESS
        )

    halves = (
        (GROK_PLATFORM, payload, "AGENTS.md"),
        (GROK_WINDOW_PLATFORM, payload / "window", "user-rules.md"),
    )
    for platform, folder, prompt_name in halves:
        surface = platform.default_surface[0]
        profile = render_profile_registry[surface].profile.merge(
            render_profile
        )

        if not folder.is_dir():
            with track(logger).create_dir(folder):
                folder.mkdir(parents=True, exist_ok=True)
        logger.debug("export prompt for surface " + surface)
        write_text_if_changed(
            logger,
            folder / prompt_name,
            generate_grok_user_system_prompt(
                use_coder=True, render_profile=profile
            ),
        )
        logger.debug("export plugins for surface " + surface)
        export_plugins_as_folders(
            platform, folder / "plugins", render_profile=profile
        )

    return payload
