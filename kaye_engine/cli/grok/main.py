"""support xAI Grok"""

from argparse import RawDescriptionHelpFormatter

from kaye_engine.cli.grok import GROK_DOC_DESCRIPTION
from kaye_engine.cli.grok.build.parser import register_grok_build_parser
from kaye_engine.cli.grok.marketplace.parser import (
    register_grok_marketplace_parser,
)
from kaye_engine.cli.grok.plugin.parser import register_grok_plugin_parser
from kaye_engine.cli.grok.skills.parser import register_grok_skills_parser
from kaye_engine.cli.grok.user_prompt.parser import (
    register_grok_user_prompt_parser,
)


def register_cli_grok_parser(  #################################################
    cli_subparser,
):  # pylint: disable=missing-function-docstring
    grok_parser = cli_subparser.add_parser(
        "grok",
        help=__doc__,
        description=__doc__ + GROK_DOC_DESCRIPTION,
        formatter_class=RawDescriptionHelpFormatter,
        aliases=["k"],
    )

    def _grok_parser_main(_):
        grok_parser.print_help()

    grok_parser.set_defaults(func=_grok_parser_main)

    grok_subparser = grok_parser.add_subparsers(
        description="export to Grok in various ways:"
    )

    register_grok_plugin_parser(grok_subparser)
    register_grok_marketplace_parser(grok_subparser)
    register_grok_skills_parser(grok_subparser)
    register_grok_user_prompt_parser(grok_subparser)
    register_grok_build_parser(grok_subparser)
