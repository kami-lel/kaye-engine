"""build the GitHub Release assets of the consumer project"""

import copy
from argparse import RawDescriptionHelpFormatter
from pathlib import Path

import kamilog
from kaye_engine.cli.verbosity import apply_verbosity_arg
from kaye_engine import PACKAGE_NAME
from kaye_engine.cli import DEFAULT_SPARSENESS
from kaye_engine.cli.claude import CLAUDE_DOC_DESCRIPTION, LOGGER_CLAUDE_NAME
from kaye_engine.cli.claude.plugin.export_zip import export_plugin_as_zip
from kaye_engine.cli.claude.plugin_marketplace_name import (
    check_setup_for_claude_cli,
)
from kaye_engine.cli.file_write import write_text_if_changed
from kaye_engine.cli.grok.build.payload import generate_grok_payload
from kaye_engine.cli.grok.exportable_name import (
    get_grok_chat_exportable,
    get_grok_merged_coder_exportable,
)
from kaye_engine.cli.grok.user_prompt.export import (
    generate_grok_user_system_prompt,
)
from kaye_engine.cli.claude.user_prompt.export import (
    export_user_system_prompt_file,
)
from kaye_engine.cli.plugin_platform.consumers import get_plugin_consumers
from kaye_engine.cli.dry_run import (
    apply_dry_run_arg,
    build_dry_run_parent_parser,
    is_dry_run,
)
from kaye_engine.cli.github_release.asset_name import (
    ASSET_DESKTOP_PLUGIN,
    ASSET_GROK_INSTALLER,
    ASSET_GROK_SYSTEM_PROMPT,
    ASSET_GROK_WINDOW_SYSTEM_PROMPT,
    ASSET_SYSTEM_PROMPT,
    ASSET_VSC_INSTALLER,
    OS_LINUX,
    OS_WINDOWS,
    PROMPT_CHAT,
    PROMPT_CODER,
    get_release_asset_name,
    get_release_asset_stem,
)
from kaye_engine.cli.github_release.grok_installer_linux import (
    build_grok_linux_installer,
)
from kaye_engine.cli.github_release.grok_installer_windows import (
    build_grok_windows_installer,
)
from kaye_engine.cli.github_release.installer_linux import (
    build_linux_installer,
)
from kaye_engine.cli.github_release.installer_windows import (
    build_windows_installer,
)
from kaye_engine.cli.render_profile_description import (
    RENDER_PROFILE_DESCRIPTION,
)
from kaye_engine.cli.render_profile_parser import (
    build_render_profile_parent_parser,
    resolve_render_profile,
)
from kaye_engine.deed import track

__all__ = ("register_github_release_parser",)

# logger  ######################################################################
logger = kamilog.getLogger(LOGGER_CLAUDE_NAME)

# constants  ===================================================================

_INSTALLER_SURFACE = "claude-vsc"

_DESCRIPTION = (
    __doc__
    + """

writes into OUTPUT, for a release workflow to attach to a GitHub Release:

- one Claude Desktop plugin .zip per plugin consumer, built as
  'claude plugin -z' builds it
- the VS Code installer for Windows (.zip) and for Linux (.run), each
  placing every plugin consumer's plugin into ~/.claude (surface
  claude-vsc, whatever --surface says)
- the User System Prompt as 2 .md files to paste by hand, for users who
  install through a marketplace: -chat (Chat Blueprint) and -coder (Chat +
  Coder Blueprint), rendered as 'claude user-system-prompt' and its -c

- the Grok Build installer for Windows (.zip) and for Linux (.run), each
  placing every plugin consumer's plugin into ~/.grok, and the Agents
  Window half on --agents-window (surfaces grok and grok-window)
- the Grok prompts to paste by hand: -chat and -coder for the terminal
  (surface grok), and 2 more for the Agents Window (surface grok-window)

each file is named REPO-VERSION-TYPE[-X].ext from the repo name
and version the consumer project registered; the default consumer's name
is left out. --dry-run lists every asset and writes nothing. Run it from a
consumer's console script, which registers them:
CONSUMER_CLI build-github-release-assets dist
"""
    + CLAUDE_DOC_DESCRIPTION
    + RENDER_PROFILE_DESCRIPTION
    + """

render defaults: surface=claude, comment=False, sparseness=0
"""
)


def _resolve_installer_render_profile(args):
    """
    :return: the render profile of the installers' payload: surface
            ``claude-vsc`` and comments shown, as ``claude vs-code-extension``
            renders it, whatever surface the zips take
    :rtype: RenderProfile
    """
    vsc_args = copy.copy(args)
    vsc_args.surface = [_INSTALLER_SURFACE]
    return resolve_render_profile(vsc_args, default_show_comment=True)


def _resolve_grok_render_profile(args, surface, *, default_show_comment):
    """
    :return: the render profile of one Grok ``surface``, keeping the other
            render flags, whatever surface the zips take
    :rtype: RenderProfile
    """
    grok_args = copy.copy(args)
    grok_args.surface = [surface] if surface else None
    return resolve_render_profile(
        grok_args, default_show_comment=default_show_comment
    )


def _export_grok_prompt_file(path, *, use_coder, render_profile):
    content = generate_grok_user_system_prompt(
        use_coder=use_coder, render_profile=render_profile
    )
    if not path.parent.is_dir():
        with track(logger).create_dir(path.parent):
            if not is_dry_run():
                path.parent.mkdir(parents=True, exist_ok=True)
    write_text_if_changed(logger, path, content)


# pylint: disable=missing-function-docstring
def register_github_release_parser(cli_subparser):  ############################
    github_release_parser = cli_subparser.add_parser(
        "build-github-release-assets",
        help=__doc__,
        description=_DESCRIPTION,
        formatter_class=RawDescriptionHelpFormatter,
        parents=[
            build_render_profile_parent_parser(
                default_surface=("claude",),
                default_sparseness=DEFAULT_SPARSENESS,
            ),
            build_dry_run_parent_parser(),
        ],
    )

    github_release_parser.add_argument(
        "output",
        metavar="OUTPUT",
        type=Path,
        help="destination folder for the release assets, e.g. dist",
    )

    kamilog.add_verbose_arguments(github_release_parser)

    def _github_release_main(args):
        apply_verbosity_arg(args)
        apply_dry_run_arg(args)
        logger.enter("{} build-github-release-assets".format(PACKAGE_NAME))
        check_setup_for_claude_cli()

        render_profile = resolve_render_profile(
            args,
            default_show_comment=False,
        )

        # every name first: an unset registry exits 1 before any write
        plugins = [
            (
                consumer,
                get_release_asset_name(
                    ASSET_DESKTOP_PLUGIN, consumer=consumer.canonical_name
                ),
            )
            for consumer in get_plugin_consumers()
        ]
        if not plugins:
            logger.critical("no plugin consumer holds an exportable")
            raise SystemExit(1)

        prompts = [
            (
                get_release_asset_name(
                    ASSET_SYSTEM_PROMPT, prompt_variant=variant
                ),
                variant == PROMPT_CODER,
            )
            for variant in (PROMPT_CHAT, PROMPT_CODER)
        ]
        installers = [
            (
                get_release_asset_name(ASSET_VSC_INSTALLER, os_name=os_name),
                build,
            )
            for os_name, build in (
                (OS_WINDOWS, build_windows_installer),
                (OS_LINUX, build_linux_installer),
            )
        ]

        grok_prompts = [
            (
                get_release_asset_name(asset_type, prompt_variant=variant),
                surface,
                variant == PROMPT_CODER,
            )
            for asset_type, surface in (
                (ASSET_GROK_SYSTEM_PROMPT, "grok"),
                (ASSET_GROK_WINDOW_SYSTEM_PROMPT, "grok-window"),
            )
            for variant in (PROMPT_CHAT, PROMPT_CODER)
        ]
        grok_installers = [
            (
                get_release_asset_name(ASSET_GROK_INSTALLER, os_name=os_name),
                build,
            )
            for os_name, build in (
                (OS_WINDOWS, build_grok_windows_installer),
                (OS_LINUX, build_grok_linux_installer),
            )
        ]
        # an unset Grok exportable exits 1 before any write
        get_grok_chat_exportable()
        get_grok_merged_coder_exportable()

        # prompts first: an unset Chat exportable exits 1 before any write
        for name, use_coder in prompts:
            export_user_system_prompt_file(
                args.output / name,
                use_coder=use_coder,
                render_profile=render_profile,
            )
        for consumer, _name in plugins:
            export_plugin_as_zip(
                args.output,
                consumer,
                render_profile=render_profile,
                zip_stem=lambda c: get_release_asset_stem(
                    ASSET_DESKTOP_PLUGIN, consumer=c.canonical_name
                ),
            )
        installer_profile = _resolve_installer_render_profile(args)
        for name, build in installers:
            build(args.output / name, render_profile=installer_profile)
        for name, surface, use_coder in grok_prompts:
            _export_grok_prompt_file(
                args.output / name,
                use_coder=use_coder,
                render_profile=_resolve_grok_render_profile(
                    args, surface, default_show_comment=False
                ),
            )
        grok_profile = _resolve_grok_render_profile(
            args, None, default_show_comment=True
        )
        for name, build in grok_installers:
            build(
                args.output / name,
                lambda folder: generate_grok_payload(
                    folder, render_profile=grok_profile
                ),
            )
        logger.done(
            "build github release assets in {}:\n{}".format(
                args.output,
                "\n".join(
                    [name for _c, name in plugins]
                    + [name for name, _c in prompts]
                    + [name for name, _b in installers]
                    + [name for name, _s, _c in grok_prompts]
                    + [name for name, _b in grok_installers]
                ),
            )
        )

    github_release_parser.set_defaults(func=_github_release_main)
