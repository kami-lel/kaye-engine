"""set up the Grok clients on this machine: prompt and enabled plugins"""

from argparse import RawDescriptionHelpFormatter
from pathlib import Path

import kamilog
from kaye_engine import PACKAGE_NAME
from kaye_engine.cli import DEFAULT_SPARSENESS
from kaye_engine.cli.dry_run import (
    apply_dry_run_arg,
    build_dry_run_parent_parser,
)
from kaye_engine.cli.grok import (
    GROK_DOC_DESCRIPTION,
    LOGGER_GROK_NAME,
    get_grok_home,
)
from kaye_engine.cli.plugin_platform.consumers import (
    check_setup_for_plugin_cli,
)
from kaye_engine.cli.render_profile_description import (
    RENDER_PROFILE_DESCRIPTION,
)
from kaye_engine.cli.render_profile_parser import (
    build_render_profile_parent_parser,
    resolve_render_profile,
)
from kaye_engine.cli.verbosity import apply_verbosity_arg

from .export import export_grok_build

# logger  ######################################################################
logger = kamilog.getLogger(LOGGER_GROK_NAME)

# constants  ===================================================================

_DESCRIPTION = (
    __doc__
    + """

which performs:

- writes AGENTS.md (Chat Blueprint + Coder Blueprint); a differing one is
  first backed up
- places one plugin folder per consumer under plugins/
- enables those plugins in config.toml by a text edit
- with --agents-window, also places the Agents Window plugins under
  CURSOR_FOLDER/plugins/local/ and writes kaye-user-rules.md, to paste into
  Customize, Rules

the steps are specified in docs/installer-algorithm-doc.md.

GROK_FOLDER/  (default: $GROK_HOME, else ~/.grok)
├── AGENTS.md
├── config.toml  (plugins enabled)
├── kaye-user-rules.md  (--agents-window only)
└── plugins/
    └── PLUGIN_NAME/
CURSOR_FOLDER/  (default: ~/.cursor, --agents-window only)
└── plugins/local/PLUGIN_NAME/

--surface is refused: both surfaces are rendered
"""
    + GROK_DOC_DESCRIPTION
    + RENDER_PROFILE_DESCRIPTION
    + """

render defaults: comment=True, sparseness=0
"""
)


def _build_main(args):
    apply_verbosity_arg(args)
    apply_dry_run_arg(args)
    logger.enter("{} grok build".format(PACKAGE_NAME))
    if args.surface:
        logger.critical("grok build renders both surfaces, drop --surface")
        raise SystemExit(1)
    check_setup_for_plugin_cli()

    export_grok_build(
        args.folder,
        args.agents_window,
        render_profile=resolve_render_profile(args, default_show_comment=True),
    )

    logger.done("set up Grok folder:\t" + str(args.folder))
    if args.agents_window is not None:
        logger.info("restart the Agents Window, or run Reload Window")


# pylint: disable=missing-function-docstring
def register_grok_build_parser(cli_subparser):  ################################
    build_parser = cli_subparser.add_parser(
        "build",
        help=__doc__,
        description=_DESCRIPTION,
        formatter_class=RawDescriptionHelpFormatter,
        aliases=["b"],
        parents=[
            build_render_profile_parent_parser(
                default_sparseness=DEFAULT_SPARSENESS,
            ),
            build_dry_run_parent_parser(),
        ],
    )

    build_parser.add_argument(
        "folder",
        nargs="?",
        metavar="GROK_FOLDER",
        type=Path,
        default=get_grok_home(),
        help="path to the .grok folder; default: $GROK_HOME or ~/.grok",
    )
    build_parser.add_argument(
        "--agents-window",
        nargs="?",
        metavar="CURSOR_FOLDER",
        type=Path,
        const=Path.home() / ".cursor",
        default=None,
        help="also set up the Agents Window; default folder: ~/.cursor",
    )

    kamilog.add_verbose_arguments(build_parser)

    build_parser.set_defaults(func=_build_main)
