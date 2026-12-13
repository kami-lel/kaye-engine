"""render the Chat Blueprint as the Grok global AGENTS.md"""

from argparse import RawDescriptionHelpFormatter

import kamilog
from kaye_engine.cli import DEFAULT_SPARSENESS
from kaye_engine.cli.cli_setup_guard import check_corpus_setup_for_cli
from kaye_engine.cli.grok import GROK_DOC_DESCRIPTION
from kaye_engine.cli.grok.user_prompt.export import (
    generate_grok_user_system_prompt,
)
from kaye_engine.cli.grok.window_platform import select_grok_platform
from kaye_engine.cli.render_profile_description import (
    RENDER_PROFILE_DESCRIPTION,
)
from kaye_engine.cli.render_profile_parser import (
    build_render_profile_parent_parser,
    resolve_render_profile,
)
from kaye_engine.cli.verbosity import apply_verbosity_arg

# constants  ===================================================================

_DESCRIPTION = (
    __doc__
    + """

result is printed to stdout

    kaye-engine grok usp > ~/.grok/AGENTS.md
"""
    + GROK_DOC_DESCRIPTION
    + RENDER_PROFILE_DESCRIPTION
    + """

render defaults: surface=grok, comment=True, sparseness=0

-c is taken by --coder, so the comment flags have no short form
"""
)


def _user_prompt_main(args):
    apply_verbosity_arg(args)
    check_corpus_setup_for_cli()

    select_grok_platform(args.surface or ())
    render_profile = resolve_render_profile(
        args,
        default_show_comment=True,
    )
    print(
        generate_grok_user_system_prompt(
            use_coder=args.coder, render_profile=render_profile
        )
    )


# pylint: disable=missing-function-docstring
def register_grok_user_prompt_parser(cli_subparser):  ##########################
    user_prompt_parser = cli_subparser.add_parser(
        "user-system-prompt",
        help=__doc__,
        description=_DESCRIPTION,
        formatter_class=RawDescriptionHelpFormatter,
        aliases=["usp"],
        parents=[
            build_render_profile_parent_parser(
                default_surface=("grok",),
                default_sparseness=DEFAULT_SPARSENESS,
            )
        ],
    )

    user_prompt_parser.add_argument(
        "-c",
        "--coder",
        action="store_true",
        default=False,
        help="append Coder Blueprint content after the Chat Blueprint",
    )

    kamilog.add_verbose_arguments(user_prompt_parser)

    user_prompt_parser.set_defaults(func=_user_prompt_main)
