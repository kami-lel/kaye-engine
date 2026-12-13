"""package every plugin as a Grok marketplace"""

from argparse import RawDescriptionHelpFormatter
from pathlib import Path

import kamilog
from kaye_engine import PACKAGE_NAME
from kaye_engine.cli import DEFAULT_SPARSENESS
from kaye_engine.cli.dry_run import (
    apply_dry_run_arg,
    build_dry_run_parent_parser,
)
from kaye_engine.cli.grok import GROK_DOC_DESCRIPTION, LOGGER_GROK_NAME
from kaye_engine.cli.grok.window_platform import select_grok_platform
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

from .export import export_grok_marketplace

# logger  ######################################################################
logger = kamilog.getLogger(LOGGER_GROK_NAME)

# constants  ===================================================================

# the default marketplace root: the home folder
DEFAULT_GROK_MARKETPLACE_ROOT = Path.home()

_DESCRIPTION = (
    __doc__
    + """

writes the surface's marketplace manifest and exports every consumer's
plugin into plugins/; --surface grok writes .grok-plugin/marketplace.json,
--surface grok-window writes .cursor-plugin/marketplace.json

ROOT/  (default: ~)
├── .grok-plugin/            (or .cursor-plugin/ for grok-window)
│   └── marketplace.json
└── plugins/
    └── PLUGIN_NAME/
        ├── .grok-plugin/    (or .cursor-plugin/ for grok-window)
        │   └── plugin.json
        └── skills/
            └── ~~  (one folder per skill)
"""
    + GROK_DOC_DESCRIPTION
    + RENDER_PROFILE_DESCRIPTION
    + """

render defaults: surface=grok, comment=False, sparseness=0
"""
)


# pylint: disable=missing-function-docstring
def register_grok_marketplace_parser(cli_subparser):  ##########################
    marketplace_parser = cli_subparser.add_parser(
        "marketplace",
        help=__doc__,
        description=_DESCRIPTION,
        formatter_class=RawDescriptionHelpFormatter,
        aliases=["m"],
        parents=[
            build_render_profile_parent_parser(
                default_surface=("grok",),
                default_sparseness=DEFAULT_SPARSENESS,
            ),
            build_dry_run_parent_parser(),
        ],
    )

    marketplace_parser.add_argument(
        "root",
        nargs="?",
        metavar="ROOT",
        type=Path,
        default=DEFAULT_GROK_MARKETPLACE_ROOT,
        help="marketplace root; default: ~",
    )

    kamilog.add_verbose_arguments(marketplace_parser)

    def _marketplace_main(args):
        apply_verbosity_arg(args)
        apply_dry_run_arg(args)
        logger.enter("{} grok marketplace".format(PACKAGE_NAME))
        check_setup_for_plugin_cli()

        render_profile = resolve_render_profile(
            args,
            default_show_comment=False,
        )

        try:
            platform = select_grok_platform(args.surface or ())
        except ValueError as err:
            logger.critical(str(err))
            raise SystemExit(1) from err
        path = export_grok_marketplace(
            args.root, render_profile=render_profile, platform=platform
        )
        logger.done("export grok marketplace\t" + str(path))

    marketplace_parser.set_defaults(func=_marketplace_main)
