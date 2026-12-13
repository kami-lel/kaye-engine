"""export all exportables as Agent Skills for Grok"""

from argparse import RawDescriptionHelpFormatter
from pathlib import Path

import kamilog
from kaye_engine import PACKAGE_NAME
from kaye_engine.cli import DEFAULT_SPARSENESS
from kaye_engine.cli.cli_setup_guard import check_corpus_setup_for_cli
from kaye_engine.cli.dry_run import (
    apply_dry_run_arg,
    build_dry_run_parent_parser,
)
from kaye_engine.cli.grok import (
    GROK_DOC_DESCRIPTION,
    LOGGER_GROK_NAME,
    get_grok_home,
)
from kaye_engine.cli.grok.window_platform import resolve_grok_folder
from kaye_engine.cli.render_profile_description import (
    RENDER_PROFILE_DESCRIPTION,
)
from kaye_engine.cli.render_profile_parser import (
    build_render_profile_parent_parser,
    resolve_render_profile,
)
from kaye_engine.cli.verbosity import apply_verbosity_arg
from kaye_engine.skill.export_folders import export_skills_as_folders

# logger  ######################################################################
logger = kamilog.getLogger(LOGGER_GROK_NAME)

_DESCRIPTION = (
    __doc__
    + """

writes one SKILL.md per exportable as its own skill folder.

FOLDER/  (default: $GROK_HOME/skills/, else ~/.grok/skills/)
├── coder-python/
│   └── SKILL.md
└── ~~  (one folder per remaining exportable)
"""
    + GROK_DOC_DESCRIPTION
    + RENDER_PROFILE_DESCRIPTION
    + """

render defaults: surface=grok, comment=False, sparseness=0
"""
)


# pylint: disable=missing-function-docstring
def register_grok_skills_parser(cli_subparser):  ###############################
    skills_parser = cli_subparser.add_parser(
        "skills",
        help=__doc__,
        description=_DESCRIPTION,
        formatter_class=RawDescriptionHelpFormatter,
        aliases=["s"],
        parents=[
            build_render_profile_parent_parser(
                default_surface=("grok",),
                default_sparseness=DEFAULT_SPARSENESS,
            ),
            build_dry_run_parent_parser(),
        ],
    )

    skills_parser.add_argument(
        "folder",
        nargs="?",
        metavar="FOLDER",
        type=Path,
        default=None,
        help="destination folder; default: $GROK_HOME/skills/ or "
        "~/.grok/skills/; required with --surface grok-window",
    )

    kamilog.add_verbose_arguments(skills_parser)

    def _skills_main(args):
        apply_verbosity_arg(args)
        apply_dry_run_arg(args)
        logger.enter("{} grok skills".format(PACKAGE_NAME))
        check_corpus_setup_for_cli()

        try:
            folder = resolve_grok_folder(
                args.folder,
                args.surface or (),
                get_grok_home() / "skills",
            )
        except ValueError as err:
            logger.critical(str(err))
            raise SystemExit(1) from err
        render_profile = resolve_render_profile(
            args,
            default_show_comment=False,
        )
        export_skills_as_folders(folder, render_profile=render_profile)
        logger.done("export grok skills as folders\t" + str(folder))

    skills_parser.set_defaults(func=_skills_main)
