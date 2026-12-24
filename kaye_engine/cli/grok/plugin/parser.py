"""export each consumer's exportables as its own Grok plugin"""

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
from kaye_engine.cli.grok.window_platform import (
    resolve_grok_folder,
    select_grok_platform,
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
from kaye_engine.consumer import get_default_consumer

from .export import export_grok_plugins_as_folders

# logger  ######################################################################
logger = kamilog.getLogger(LOGGER_GROK_NAME)

# constants  ===================================================================


_DESCRIPTION = (
    __doc__
    + """

writes, per consumer, the Grok .grok-plugin/plugin.json and one SKILL.md
per exportable of that consumer under PLUGIN_NAME/skills/. CONSUMER selects
one consumer's plugin, default: the default consumer the consumer project
registered; naming it needs FOLDER first (plugin . NAME).

FOLDER/  (default: $GROK_HOME/plugins/, else ~/.grok/plugins/)
└── PLUGIN_NAME/
    ├── .grok-plugin/
    │   └── plugin.json
    └── skills/
        ├── coder-python/
        │   └── SKILL.md
        └── ~~  (one folder per remaining skill)
"""
    + GROK_DOC_DESCRIPTION
    + RENDER_PROFILE_DESCRIPTION
    + """

render defaults: surface=grok, comment=False, sparseness=0
"""
)


# pylint: disable=missing-function-docstring
def register_grok_plugin_parser(cli_subparser):  ###############################
    plugin_parser = cli_subparser.add_parser(
        "plugin",
        help=__doc__,
        description=_DESCRIPTION,
        formatter_class=RawDescriptionHelpFormatter,
        aliases=["p"],
        parents=[
            build_render_profile_parent_parser(
                default_surface=("grok",),
                default_sparseness=DEFAULT_SPARSENESS,
            ),
            build_dry_run_parent_parser(),
        ],
    )

    plugin_parser.add_argument(
        "folder",
        nargs="?",
        metavar="FOLDER",
        type=Path,
        default=None,
        help="destination folder; default: $GROK_HOME/plugins/ or "
        "~/.grok/plugins/; required with --surface grok-window",
    )

    plugin_parser.add_argument(
        "consumer",
        nargs="?",
        metavar="CONSUMER",
        default=None,
        help="export only this consumer's plugin; default: the default "
        "consumer of the consumer project",
    )

    kamilog.add_verbose_arguments(plugin_parser)

    def _plugin_main(args):
        apply_verbosity_arg(args)
        apply_dry_run_arg(args)
        logger.enter("{} grok plugin".format(PACKAGE_NAME))
        check_setup_for_plugin_cli()

        consumer_name = args.consumer
        if consumer_name is None:
            consumer_name = get_default_consumer().canonical_name
        render_profile = resolve_render_profile(
            args,
            default_show_comment=False,
        )

        try:
            folder = resolve_grok_folder(
                args.folder,
                args.surface or (),
                get_grok_home() / "plugins",
            )
            export_grok_plugins_as_folders(
                folder,
                render_profile=render_profile,
                consumer_name=consumer_name,
                platform=select_grok_platform(args.surface or ()),
            )
        except ValueError as err:
            logger.critical(str(err))
            raise SystemExit(1) from err
        logger.done("export grok plugin as folder\t" + str(folder))

    plugin_parser.set_defaults(func=_plugin_main)
