"""support xAI Grok"""

from argparse import RawDescriptionHelpFormatter

from kaye_engine.cli.grok import GROK_DOC_DESCRIPTION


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

    grok_parser.add_subparsers(description="export to Grok in various ways:")
