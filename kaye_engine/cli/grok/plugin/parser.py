"""export each consumer's exportables as its own Grok plugin"""

import os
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
from kaye_engine.cli.grok.platform import GROK_PLATFORM
from kaye_engine.cli.grok.window_platform import GROK_WINDOW_PLATFORM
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


def _select_grok_platform(surface_names):
    """
    :param surface_names: the ``--surface`` names chosen
    :type surface_names: Iterable[str]
    :return: the platform those surfaces write for
    :rtype: PluginPlatform
    :raises ValueError: when the surfaces are neither ``grok`` nor
            ``grok-window``
    """
    names = tuple(surface_names)
    if names == ("grok",):
        return GROK_PLATFORM
    if names == ("grok-window",):
        return GROK_WINDOW_PLATFORM
    raise ValueError(
        "grok plugin takes --surface grok or grok-window, not: "
        + ", ".join(names)
    )


def _get_default_grok_plugins_folder():
    """
    :return: ``$GROK_HOME/plugins``, or ``~/.grok/plugins`` when unset
    :rtype: Path
    """
    grok_home = os.environ.get("GROK_HOME")
    if grok_home:
        return Path(grok_home) / "plugins"
    return Path.home() / ".grok" / "plugins"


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
        default=_get_default_grok_plugins_folder(),
        help="destination folder; default: $GROK_HOME/plugins/ or "
        "~/.grok/plugins/",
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
            export_grok_plugins_as_folders(
                args.folder,
                render_profile=render_profile,
                consumer_name=consumer_name,
                platform=_select_grok_platform(args.surface or ()),
            )
        except ValueError as err:
            logger.critical(str(err))
            raise SystemExit(1) from err
        logger.done("export grok plugin as folder\t" + str(args.folder))

    plugin_parser.set_defaults(func=_plugin_main)
