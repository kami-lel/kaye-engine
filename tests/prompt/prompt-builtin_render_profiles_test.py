"""
prompt-builtin_render_profiles_test.py

Unit Tests (using pytest) for:

- the built-in claude and claude-vsc profiles
- the built-in continue, hermes, comfy, codex, grok and grok-window profiles
- AFFORDANCE_GROUPS
- BUILTIN_AFFORDANCES remarks
- register_builtin_render_profiles()
"""

import pytest

from kaye_engine.prompt.affordance_registry import (
    affordance_registry,
    variant_registry,
)
from kaye_engine.prompt.blueprint.render_profile_registry import (
    render_profile_registry,
)
from kaye_engine.prompt.builtin_affordances import (
    AFFORDANCE_GROUPS,
    BUILTIN_AFFORDANCES,
)
from kaye_engine.prompt.builtin_render_profiles import (
    register_builtin_render_profiles,
)
from tests.consumer_helper import isolated_render_profiles

_IDENTITY_NAMES = ("for Claude", "for Claude VSC")
_RETIRED_NAMES = ("chat", "cowork", "code", "vsc", "ioschat")
_RENAMED_WIDGET_VARIANTS = (
    "Claude:show-widget",
    "Claude:comparison-card-display",
    "Claude:featured-card-display",
    "Claude:product-carousel-display",
    "Claude:itinerary-display",
    "Claude:link-preview-display",
    "Claude:message-compose",
    "Claude:options-card-display",
    "Claude:step-card-display",
    "Claude:places-list-display",
    "Claude:places-map-display",
    "Claude:recipe-display",
    "Claude:weather-fetch",
    "Claude:places-search",
)


def _profile(name):
    return render_profile_registry[name].profile


CLAUDE_PROFILE = _profile("claude")
VSC_PROFILE = _profile("claude-vsc")
CONTINUE_PROFILE = _profile("continue")
HERMES_PROFILE = _profile("hermes")
COMFY_PROFILE = _profile("comfy")
CODEX_PROFILE = _profile("codex")
GROK_PROFILE = _profile("grok")
GROK_WINDOW_PROFILE = _profile("grok-window")


# Pytest unit tests  ###########################################################
class TestAffordances:

    def test_claude_profile_carries_chat_and_code_tools(_):
        assert "Claude:Skill" in CLAUDE_PROFILE.variants
        assert "Claude:weather-fetch" in CLAUDE_PROFILE.variants
        assert "Claude:ReportFindings" in CLAUDE_PROFILE.variants

    @pytest.mark.parametrize("name", _RENAMED_WIDGET_VARIANTS)
    def test_claude_profile_carries_renamed_widget_variant(_, name):
        assert name in CLAUDE_PROFILE.variants

    def test_claude_profile_carries_ios_calendar(_):
        for name in (
            "Claude:iOS:Calendar:EventEdit",
            "Claude:iOS:Calendar:EventInfo",
            "Claude:iOS:Calendar:Subcalendar",
        ):
            assert name in CLAUDE_PROFILE.variants

    def test_claude_profile_has_no_vsc_only_or_hermes_variant(_):
        assert "Claude:getDiagnostics" not in CLAUDE_PROFILE.variants
        assert not any(
            name.startswith("Hermes:") for name in CLAUDE_PROFILE.variants
        )

    def test_vsc_profile_tools(_):
        assert "Claude:getDiagnostics" in VSC_PROFILE.variants
        assert "Claude:Agent~" in VSC_PROFILE.variants
        assert "Claude:PowerShell" not in VSC_PROFILE.variants
        assert "Claude:weather-fetch" not in VSC_PROFILE.variants

    @pytest.mark.parametrize("profile", [CLAUDE_PROFILE, VSC_PROFILE])
    def test_git_and_image_model_on_every_claude_surface(_, profile):
        assert "git" in profile.variants
        assert "QwenImage" in profile.variants

    def test_combined_surfaces_deduplicate(_):
        result = CLAUDE_PROFILE.merge(VSC_PROFILE).variants

        assert result.count("Claude:Skill") == 1
        assert "Claude:getDiagnostics" in result


class TestIdentityNamesAreNotVariants:

    def test_identity_names_absent_from_every_surfaces_variants(_):
        for name in _IDENTITY_NAMES:
            for entry in render_profile_registry.values():
                assert name not in entry.profile.variants


class TestConditionalSidecars:

    def test_bracket_wraps_affordance_names(_):
        assert "[Claude:Skill]" in CLAUDE_PROFILE.conditional_sidecars

    def test_universal_identity_on_both_claude_profiles(_):
        assert "[for Claude]" in CLAUDE_PROFILE.conditional_sidecars
        assert "[for Claude]" in VSC_PROFILE.conditional_sidecars

    def test_claude_vsc_present_only_on_vsc(_):
        assert "[for Claude VSC]" in VSC_PROFILE.conditional_sidecars
        assert "[for Claude VSC]" not in CLAUDE_PROFILE.conditional_sidecars

    def test_claude_vsc_survives_merge(_):
        combined = CLAUDE_PROFILE.merge(VSC_PROFILE)

        assert "[for Claude VSC]" in combined.conditional_sidecars

    def test_retired_identity_markers_gone(_):
        for entry in render_profile_registry.values():
            for marker in (
                "[ClaudeChat]",
                "[ClaudeCode]",
                "[ClaudeCowork]",
                "[ClaudeiOSChat]",
            ):
                assert marker not in entry.profile.conditional_sidecars

    def test_avoid_sidecar_on_every_profile(_):
        for entry in render_profile_registry.values():
            assert "avoid" in entry.profile.conditional_sidecars


class TestRegistry:

    def test_every_built_in_name_present_in_order(_):
        assert list(render_profile_registry)[:8] == [
            "claude",
            "claude-vsc",
            "continue",
            "hermes",
            "comfy",
            "codex",
            "grok",
            "grok-window",
        ]

    def test_retired_names_are_gone(_):
        for name in _RETIRED_NAMES:
            assert name not in render_profile_registry

    def test_remarks(_):
        assert {
            name: entry.remark
            for name, entry in render_profile_registry.items()
        } == {
            "claude": "Anthropic Claude apps: chat, Cowork, Code, iOS",
            "claude-vsc": "Anthropic Claude Code extension for Microsoft"
            " Visual Studio Code",
            "continue": "Continue.dev rules",
            "hermes": "Hermes Agents",
            "comfy": "Comfy Org ComfyUI image prompts",
            "codex": "OpenAI Codex: CLI, IDE extension, app",
            "grok": "xAI Grok terminal: grok",
            "grok-window": "xAI Grok Agents Window",
        }

    def test_img_name_is_gone(_):
        assert "img" not in render_profile_registry

    def test_every_profile_variant_is_a_registered_variant(_):
        for entry in render_profile_registry.values():
            for name in entry.profile.variants or ():
                assert name in variant_registry, (entry.name, name)

    def test_repeated_call_is_idempotent(_):
        before = dict(render_profile_registry)
        register_builtin_render_profiles()
        assert render_profile_registry == before

    def test_registers_into_an_empty_registry(_):
        with isolated_render_profiles():
            register_builtin_render_profiles()
            assert len(render_profile_registry) == 8


class TestAffordanceGroups:

    def test_every_variant_registered(_):
        for affordance_name, variant_names in AFFORDANCE_GROUPS.items():
            for name in variant_names:
                assert variant_registry[name].affordance_name == (
                    affordance_name
                )

    def test_cli_registers_all_variants(_):
        assert set(AFFORDANCE_GROUPS["cli"]) == {
            "Claude:Bash",
            "Claude:PowerShell",
            "Claude:bash_tool",
            "Claude:Terminal~",
            "Hermes:terminal",
            "Hermes:process_manage",
            "Hermes:execute_code",
            "Hermes:read_terminal",
            "Hermes:close_terminal",
            "Codex:shell",
            "Grok:run_terminal_command",
        }

    def test_ask_user_question_registers_both_variants(_):
        assert set(AFFORDANCE_GROUPS["ask-user-question"]) == {
            "Claude:ask_user_input_v0",
            "Claude:AskUserQuestion",
            "Hermes:clarify",
            "Codex:request_user_input",
            "Grok:ask_user_question",
        }

    def test_web_registers_one_variant(_):
        assert set(AFFORDANCE_GROUPS["web"]) == {
            "Claude:Web~",
            "Hermes:web_search",
            "Hermes:web_extract",
            "Codex:web_search",
            "Grok:web~",
        }

    @pytest.mark.parametrize(
        "group, suffix",
        [
            ("calendar-event-edit", "EventEdit"),
            ("calendar-event-info", "EventInfo"),
            ("calendar-subcalendar", "Subcalendar"),
        ],
    )
    def test_calendar_groups_register_both_variants(_, group, suffix):
        variants = AFFORDANCE_GROUPS[group]

        assert len(variants) == 2
        assert all(name.endswith(suffix) for name in variants)

    def test_email_and_gtd_register_one_variant(_):
        assert set(AFFORDANCE_GROUPS["email-management"]) == {
            "Claude:Gmail",
        }
        assert set(AFFORDANCE_GROUPS["getting-things-done"]) == {
            "Claude:TickTick",
        }

    def test_spreadsheet_registers_google_sheets_variant(_):
        assert AFFORDANCE_GROUPS["spreadsheet"] == (
            "Claude:GoogleSheets~",
        )

    def test_vsc_profile_carries_google_sheets_variant(_):
        assert "Claude:GoogleSheets~" in VSC_PROFILE.variants

    def test_image_model_registers_qwen_image(_):
        assert AFFORDANCE_GROUPS["image-model"] == ("QwenImage",)

    def test_identity_names_never_registered(_):
        for name in _IDENTITY_NAMES:
            assert name not in AFFORDANCE_GROUPS


class TestContentAndInteractionVariants:

    @pytest.mark.parametrize(
        "affordance, variant",
        [
            ("file-search", "Claude:FileSearch~"),
            ("skill", "Claude:~Skills"),
            ("tool", "Claude:ToolSearch"),
            ("user-message", "Claude:SendUserMessage"),
            ("user-message", "Claude:ShowOnboardingRolePicker"),
            ("connector", "Claude:Connector~"),
            ("plugin", "Claude:Plugin~"),
            ("mcp-resource", "Claude:McpResource~"),
            ("doc", "Claude:Docs~"),
            ("pdf-viewer", "Claude:PDFViewer~"),
        ],
    )
    def test_variant_registered_under_affordance(_, affordance, variant):
        assert variant in AFFORDANCE_GROUPS[affordance]
        assert variant_registry[variant].affordance_name == affordance


class TestBrowserAndDeviceVariants:

    @pytest.mark.parametrize(
        "affordance, variant",
        [
            ("cli", "Claude:Terminal~"),
            ("browser", "Claude:Browser~"),
            ("browser", "Claude:Chrome~"),
            ("browser", "Claude:RemoteBrowser~"),
            ("computer-use", "Claude:ComputerUse~"),
            ("computer-use", "Claude:RemoteDevice~"),
            ("ide-diagnostics", "Claude:getDiagnostics"),
        ],
    )
    def test_variant_registered_under_affordance(_, affordance, variant):
        assert variant in AFFORDANCE_GROUPS[affordance]
        assert variant_registry[variant].affordance_name == affordance


class TestSessionAndSchedulingVariants:

    @pytest.mark.parametrize(
        "affordance, variant",
        [
            ("cron", "Claude:CodeRemote~"),
            ("cron", "Claude:ScheduledTasks~"),
            ("artifact", "Claude:RemoteArtifact~"),
            ("connector", "Claude:ccd_connectors~"),
            ("agent", "Claude:ccd_session~"),
            ("agent", "Claude:ccd_session_mgmt~"),
            ("app-management", "Claude:ccd_directory~"),
            ("app-management", "Claude:ccd_host~"),
            ("app-management", "Claude:ccd_pr~"),
            ("app-management", "Claude:ccd_settings~"),
            ("app-management", "Claude:ccd_sidebar~"),
            ("app-management", "Claude:ccd_turn~"),
            ("app-management", "Claude:ccd_view~"),
            ("app-management", "Claude:ccd_window~"),
            ("chat-utility", "Claude:claude_ai~"),
        ],
    )
    def test_variant_registered_under_affordance(_, affordance, variant):
        assert variant in AFFORDANCE_GROUPS[affordance]
        assert variant_registry[variant].affordance_name == affordance


class TestNewWidgetVariants:

    @pytest.mark.parametrize(
        "affordance, variant",
        [
            ("chart-display", "Claude:chart-display"),
            ("quiz-display", "Claude:quiz-display"),
            ("translation-display", "Claude:translation-display"),
            ("sports-data-fetch", "Claude:fetch-sports-data"),
        ],
    )
    def test_variant_registered_under_affordance(_, affordance, variant):
        assert variant in AFFORDANCE_GROUPS[affordance]
        assert variant_registry[variant].affordance_name == affordance

    @pytest.mark.parametrize(
        "variant",
        [
            "Claude:chart-display",
            "Claude:quiz-display",
            "Claude:translation-display",
            "Claude:fetch-sports-data",
        ],
    )
    def test_variant_in_claude_profile_not_in_vsc(_, variant):
        assert variant in CLAUDE_PROFILE.variants
        assert variant not in VSC_PROFILE.variants


class TestRemovedWidgetBundle:

    def test_widgets_bundle_unregistered(_):
        assert "Claude:widgets~" not in variant_registry
        assert "Claude:widgets~" not in AFFORDANCE_GROUPS["chat-utility"]


class TestHermesVariants:

    def test_47_hermes_variants_each_with_own_affordance(_):
        names = [
            name
            for variants in AFFORDANCE_GROUPS.values()
            for name in variants
            if name.startswith("Hermes:")
        ]

        assert len(names) == 47
        assert len(set(names)) == 47

    @pytest.mark.parametrize(
        "affordance, variant",
        [
            ("ask-user-question", "Hermes:clarify"),
            ("file-edit", "Hermes:patch"),
            ("cli", "Hermes:terminal"),
            ("web", "Hermes:web_extract"),
            ("skill", "Hermes:skill_manage"),
            ("agent", "Hermes:delegate_task"),
            ("memory", "Hermes:memory"),
            ("cron", "Hermes:cronjob_manage"),
            ("task-tracking", "Hermes:todo_list"),
            ("file-search", "Hermes:search_files"),
            ("tool", "Hermes:tool_call"),
            ("browser", "Hermes:browser_vision"),
            ("browser-vault", "Hermes:browser_vault_unlock"),
            ("image-vision", "Hermes:vision_analyze"),
            ("text-to-speech", "Hermes:text_to_speech"),
            ("session-search", "Hermes:session_search"),
            ("desktop", "Hermes:read_window_below"),
        ],
    )
    def test_variant_registered_under_affordance(_, affordance, variant):
        assert variant in AFFORDANCE_GROUPS[affordance]
        assert variant_registry[variant].affordance_name == affordance


class TestBuiltinRemarks:

    def test_counts(_):
        assert len(BUILTIN_AFFORDANCES) == 65
        assert sum(len(v) for _, v in BUILTIN_AFFORDANCES.values()) == 155

    def test_affordance_groups_derived_from_data(_):
        assert AFFORDANCE_GROUPS == {
            name: tuple(variants)
            for name, (_, variants) in BUILTIN_AFFORDANCES.items()
        }

    def test_registered_remarks_match_data(_):
        for name, (remark, variants) in BUILTIN_AFFORDANCES.items():
            assert affordance_registry[name].remark == remark
            for variant_name, variant_remark in variants.items():
                assert variant_registry[variant_name].remark == variant_remark

    def test_every_remark_is_short_lowercase_text_without_period(_):
        # a bundled variant (``~``) lists its tools, so it may run longer
        remarks = []
        for remark, variants in BUILTIN_AFFORDANCES.values():
            remarks.append((remark, 40))
            for name, variant_remark in variants.items():
                is_bundle = name.endswith("~")
                remarks.append((variant_remark, 120 if is_bundle else 40))

        for remark, max_len in remarks:
            assert remark, remark
            assert remark[0].islower(), remark
            assert not remark.endswith("."), remark
            assert len(remark) <= max_len, remark


class TestContinueProfile:

    def test_no_variants_but_gating_on(_):
        assert CONTINUE_PROFILE.variants == ()

    def test_only_avoid_sidecar(_):
        assert CONTINUE_PROFILE.conditional_sidecars == ("avoid",)

    def test_no_image_model(_):
        assert "QwenImage" not in CONTINUE_PROFILE.variants


class TestHermesProfile:

    def test_carries_every_hermes_variant_and_the_image_model(_):
        hermes = [
            name
            for name in HERMES_PROFILE.variants
            if name.startswith("Hermes:")
        ]

        assert len(hermes) == 47
        assert "QwenImage" in HERMES_PROFILE.variants
        assert len(HERMES_PROFILE.variants) == 48

    def test_no_claude_variant(_):
        assert not any(
            name.startswith("Claude:") for name in HERMES_PROFILE.variants
        )

    def test_identity_and_avoid_sidecars(_):
        sidecars = HERMES_PROFILE.conditional_sidecars

        assert "[for Hermes]" in sidecars
        assert "[Hermes:terminal]" in sidecars
        assert "[QwenImage]" in sidecars
        assert "avoid" in sidecars


class TestComfyProfile:

    def test_image_model_is_the_only_variant(_):
        assert COMFY_PROFILE.variants == ("QwenImage",)

    def test_no_file_edit_variant(_):
        for name in AFFORDANCE_GROUPS["file-edit"]:
            assert name not in COMFY_PROFILE.variants

    def test_no_claude_identity_sidecar(_):
        assert "[for Claude]" not in COMFY_PROFILE.conditional_sidecars
        assert "avoid" in COMFY_PROFILE.conditional_sidecars


class TestCodexProfile:

    def test_carries_every_codex_variant_git_and_image_model(_):
        codex = [
            name for name in CODEX_PROFILE.variants if name.startswith("Codex:")
        ]

        assert codex == [
            "Codex:request_user_input",
            "Codex:apply_patch",
            "Codex:update_plan",
            "Codex:shell",
            "Codex:web_search",
            "Codex:view_image",
        ]
        assert CODEX_PROFILE.variants[-2:] == ("git", "QwenImage")

    def test_no_claude_or_hermes_variant(_):
        assert not any(
            name.startswith(("Claude:", "Hermes:"))
            for name in CODEX_PROFILE.variants
        )

    def test_identity_and_avoid_sidecars(_):
        sidecars = CODEX_PROFILE.conditional_sidecars

        assert "[for Codex]" in sidecars
        assert "[Codex:shell]" in sidecars
        assert "[for Claude]" not in sidecars
        assert sidecars[-1] == "avoid"


class TestGrokProfiles:

    def test_terminal_carries_every_grok_variant_git_and_image_model(_):
        grok = [
            name for name in GROK_PROFILE.variants if name.startswith("Grok:")
        ]

        assert set(grok) == {
            "Grok:ask_user_question",
            "Grok:search_replace/write~",
            "Grok:todo_write",
            "Grok:run_terminal_command",
            "Grok:spawn_subagent~",
            "Grok:enter/exit_plan_mode",
            "Grok:scheduler~",
            "Grok:memory~",
            "Grok:web~",
            "Grok:monitor",
            "Grok:grep/list_dir~",
            "Grok:search_tool/use_tool",
            "Grok:skill",
            "Grok:lsp",
            "Grok:image_gen~",
        }
        assert GROK_PROFILE.variants[-2:] == ("git", "QwenImage")

    def test_window_carries_no_tool_variant(_):
        assert GROK_WINDOW_PROFILE.variants == ("git", "QwenImage")

    @pytest.mark.parametrize("profile", [GROK_PROFILE, GROK_WINDOW_PROFILE])
    def test_no_other_clients_variant_or_identity(_, profile):
        assert not any(
            name.startswith(("Claude:", "Codex:", "Hermes:"))
            for name in profile.variants
        )
        for marker in ("[for Claude]", "[for Codex]", "[for Hermes]"):
            assert marker not in profile.conditional_sidecars

    def test_identity_and_avoid_sidecars(_):
        terminal = GROK_PROFILE.conditional_sidecars
        window = GROK_WINDOW_PROFILE.conditional_sidecars

        assert "[for Grok]" in terminal
        assert "[for Grok Window]" not in terminal
        assert "[for Grok]" in window
        assert "[for Grok Window]" in window
        assert "[Grok:skill]" in terminal
        assert not any(name.startswith("[Grok:") for name in window)
        assert terminal[-1] == window[-1] == "avoid"
