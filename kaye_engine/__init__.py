"""
Kaye Python Package API
"""

__all__ = (
    "KAYE_ENGINE_DISPLAY_NAME",
    "LOGGER_NAME",
    "PACKAGE_NAME",
    "AbbrData",
    "DynamicSubstitution",
    "StringDynamicSubstitution",
    "bind_registrars",
    "clear_corpus_tree",
    "get_corpus_tree",
    "glossary_blueprint",
    "load_corpus_tree",
    "populate_abbr_data_with_json_file",
    "override_blueprint",
    "override_exportable",
    "register_abbr_glossary",
    "register_blueprint",
    "mark_as_leaf",
    "register_comment_line",
    "register_consumer",
    "set_abbr_group_consumer",
    "set_default_consumer",
    "set_entry_consumer",
    "set_repo_name",
    "set_repo_version",
    "register_corpus_under_node",
    "register_image_prompt_exportable",
    "register_render_profile",
    "register_dynamic_substitution",
    "register_leaf",
    "register_md_file_dynamic_substitution",
    "register_node",
    "setup_claude_cli",
    "setup_codex_cli",
    "setup_grok_cli",
    "setup_hermes_cli",
    "walk_and_checkmark",
)


# installed distribution name, for importlib.metadata lookups
PACKAGE_NAME = "kaye-engine"
KAYE_ENGINE_DISPLAY_NAME = "Kaye Engine"
LOGGER_NAME = "kaye-engine"


# pylint: disable=wrong-import-position
from kaye_engine.abbr_collection import (
    AbbrData,
    populate_abbr_data_with_json_file,
    register_abbr_glossary,
)
from kaye_engine.cli.claude.setup import setup_claude_cli
from kaye_engine.cli.codex.setup import setup_codex_cli
from kaye_engine.cli.grok.setup import setup_grok_cli
from kaye_engine.cli.hermes.setup import setup_hermes_cli
from kaye_engine.cli.exportable_abbr import set_abbr_group_consumer
from kaye_engine.consumer import (
    register_consumer,
    set_default_consumer,
    set_entry_consumer,
)
from kaye_engine.repo import set_repo_name, set_repo_version
from kaye_engine.exportable import register_image_prompt_exportable
from kaye_engine.prompt import (
    DynamicSubstitution,
    StringDynamicSubstitution,
    clear_corpus_tree,
    get_corpus_tree,
    load_corpus_tree,
    override_blueprint,
    override_exportable,
    register_blueprint,
    register_comment_line,
    register_corpus_under_node,
    register_dynamic_substitution,
    register_render_profile,
)
from kaye_engine.registration import (
    bind_registrars,
    glossary_blueprint,
    mark_as_leaf,
    register_leaf,
    register_md_file_dynamic_substitution,
    register_node,
    walk_and_checkmark,
)
