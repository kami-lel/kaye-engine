"""
main parser for Kaye Python CLI
"""

from argparse import ArgumentParser
from importlib.metadata import PackageNotFoundError, version

from kaye_engine import KAYE_ENGINE_DISPLAY_NAME, PACKAGE_NAME
from kaye_engine.cli.blueprint.main_parser import register_cli_blueprint_parser
from kaye_engine.cli.claude.main import register_cli_claude_parser
from kaye_engine.cli.codex.main import register_cli_codex_parser
from kaye_engine.cli.continue_ai.parser import register_continue_parser
from kaye_engine.cli.dynamic_node.parser import register_dynamic_node_parser
from kaye_engine.cli.dynamic_substitution_parser import (
    register_dynamic_substitution_parser,
)
from kaye_engine.cli.exportable_as_json_parser import (
    register_exportable_as_json_parser,
)
from kaye_engine.cli.exportable_parser import register_exportable_parser
from kaye_engine.cli.github_marketplace.parser import (
    register_github_marketplace_parser,
)
from kaye_engine.cli.github_release.parser import (
    register_github_release_parser,
)
from kaye_engine.cli.glossary_parser import register_glossary_parser
from kaye_engine.cli.grok.main import register_cli_grok_parser
from kaye_engine.cli.hermes.parser import register_hermes_parser
from kaye_engine.cli.list_affordance_parser import (
    register_list_affordance_parser,
)
from kaye_engine.cli.list_variant_parser import register_list_variant_parser
from kaye_engine.cli.render_profile_list_parser import (
    register_render_profile_list_parser,
)
from kaye_engine.cli.open_webui.parser import (
    register_sync_open_webui_skills_parser,
)
from kaye_engine.cli.skill.parser import register_skill_parser

__all__ = ("register_cli_main_parser", "register_cli_subcommands")


# constants  ###################################################################
PROGRAM_NAME = "kaye-engine"
UNINSTALLED_VERSION_TEXT = "unknown (not installed)"
DESCRIPTION = (
    KAYE_ENGINE_DISPLAY_NAME
    + " CLI: compile a Markdown prompt corpus into agent skills"
)


# Helpers  #####################################################################
def _get_version_text(package_name):
    """
    the ``--version`` text of ``package_name``, so an uninstalled
    distribution still builds every command

    :param package_name: distribution whose version is read
    :type package_name: str
    :return: its installed version, else ``unknown (not installed)``
    :rtype: str
    """
    try:
        return str(version(package_name))
    except PackageNotFoundError:
        return UNINSTALLED_VERSION_TEXT


# Public API  ##################################################################
def register_cli_subcommands(cli_subparser):
    """
    register every engine-owned subcommand (``blueprint``, ``claude``,
    ``codex``, ``grok``, ``continue``, ``hermes``, the dynamic-node command, the
    dynamic-substitution command, the exportable command, the
    export-json command, ``affordance``, ``variant``,
    ``render-profile``, ``glossary``, ``skill``, the
    build-github-release-assets and build-github-marketplace commands,
    and the sync-open-webui-skills command) onto an
    existing subparsers action, so sibling packages can compose their own
    top-level parser
    with engine's subcommands mixed in, instead of only being able to
    add to the subparser :func:`register_cli_main_parser` hands back

    :param cli_subparser: subparsers action to register subcommands onto
    :type cli_subparser: argparse._SubParsersAction
    """
    register_cli_blueprint_parser(cli_subparser)
    register_cli_claude_parser(cli_subparser)
    register_cli_codex_parser(cli_subparser)
    register_cli_grok_parser(cli_subparser)
    register_continue_parser(cli_subparser)
    register_hermes_parser(cli_subparser)
    register_dynamic_node_parser(cli_subparser)
    register_dynamic_substitution_parser(cli_subparser)
    register_exportable_as_json_parser(cli_subparser)
    register_exportable_parser(cli_subparser)
    register_list_affordance_parser(cli_subparser)
    register_list_variant_parser(cli_subparser)
    register_render_profile_list_parser(cli_subparser)
    register_glossary_parser(cli_subparser)
    register_github_release_parser(cli_subparser)
    register_github_marketplace_parser(cli_subparser)
    register_sync_open_webui_skills_parser(cli_subparser)
    register_skill_parser(cli_subparser)


# Main Entry Point  ############################################################
def register_cli_main_parser(
    package_name=PACKAGE_NAME, program_name=PROGRAM_NAME
):
    """
    build the top-level Kaye CLI parser and register its subcommands

    every console script built on this parser shows the same ``--help``
    text; only the usage line and ``--version`` name the given package

    :param package_name: distribution whose version ``--version`` prints
    :type package_name: str
    :param program_name: name shown as the CLI's ``prog`` in the usage line
    :type program_name: str
    :return: top-level parser and its subparsers action
    :rtype: tuple(ArgumentParser, argparse._SubParsersAction)
    """
    parser = ArgumentParser(prog=program_name, description=DESCRIPTION)
    parser.add_argument(
        "--version",
        action="version",
        version=_get_version_text(package_name),
    )
    parser.set_defaults(func=lambda _: parser.print_help())
    subparser = parser.add_subparsers(title="subcommands")

    register_cli_subcommands(subparser)

    return parser, subparser
