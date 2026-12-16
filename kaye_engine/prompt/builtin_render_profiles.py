"""
builtin_render_profiles.py

define ``register_builtin_render_profiles`` -- registers the 8 render
profiles the engine ships, each with its remark, and runs once when
``kaye_engine.prompt`` is imported
"""

from .blueprint.render_profile import RenderProfile
from .blueprint.render_profile_registry import (
    register_render_profile,
    render_profile_registry,
)
from .builtin_affordances import (
    BUILTIN_AFFORDANCES,
    register_builtin_affordances,
)

__all__ = ("register_builtin_render_profiles",)


# constants  ###################################################################

# on every Claude surface by default: `git`, and the target diffusion
# model, which is not a Claude tool
_COMMON_AFFORDANCES = ("git", "QwenImage")

# the one Claude variant no Chat or Code surface carries (VSC only)
_VSC_ONLY_AFFORDANCES = ("Claude:getDiagnostics",)

# every other Claude variant: Chat and Code tools, iOS calendar included
_CLAUDE_AFFORDANCES = (
    tuple(
        name
        for _, variants in BUILTIN_AFFORDANCES.values()
        for name in variants
        if name.startswith("Claude:") and name not in _VSC_ONLY_AFFORDANCES
    )
    + _COMMON_AFFORDANCES
)

# the tools Claude Code in Visual Studio Code carries
_VSC_AFFORDANCES = (
    "Claude:Read/Write/Edit~",
    "Claude:NotebookEdit",
    "Claude:Bash",
    "Claude:Agent~",
    "Claude:Task~",
    "Claude:TodoWrite",
    "Claude:Enter/ExitPlanMode",
    "Claude:Enter/ExitWorktree",
    "Claude:CronCreate/Delete/List",
    "Claude:Monitor",
    "Claude:RemoteTrigger",
    "Claude:ScheduleWakeup",
    "Claude:AskUserQuestion",
    "Claude:PushNotification",
    "Claude:ReportFindings",
    "Claude:SendUserFile",
    "Claude:Web~",
    "Claude:McpResource~",
    "Claude:Skill",
    "Claude:ToolSearch",
    "Claude:Artifact",
    "Claude:DesignSync",
    "Claude:Docs~",
    "Claude:PDFViewer~",
    "Claude:Gmail",
    "Claude:GoogleSheets~",
    "Claude:TickTick",
    "Claude:getDiagnostics",
) + _COMMON_AFFORDANCES

# every Hermes tool variant, plus the image model
_HERMES_AFFORDANCES = (
    tuple(
        name
        for _, variants in BUILTIN_AFFORDANCES.values()
        for name in variants
        if name.startswith("Hermes:")
    )
    + ("QwenImage",)
)

# every Codex tool variant, plus git and the image model
_CODEX_AFFORDANCES = tuple(
    name
    for _, variants in BUILTIN_AFFORDANCES.values()
    for name in variants
    if name.startswith("Codex:")
) + ("git", "QwenImage")

# every Grok terminal tool variant, plus git and the image model
_GROK_AFFORDANCES = tuple(
    name
    for _, variants in BUILTIN_AFFORDANCES.values()
    for name in variants
    if name.startswith("Grok:")
) + ("git", "QwenImage")

# the Grok Agents Window documents no tool name, so no Grok variant: every
# tool affordance renders its Lack
_GROK_WINDOW_AFFORDANCES = ("git", "QwenImage")

# identity marker every Claude surface shares
_UNIVERSAL_SIDECAR = "for Claude"

# platform-identity marker of the Hermes Agents surface
_HERMES_SIDECAR = "for Hermes"

# platform-identity marker of the OpenAI Codex surface
_CODEX_SIDECAR = "for Codex"

# platform-identity markers of the Grok surfaces: the first on both, the
# second on the Agents Window alone
_GROK_SIDECAR = "for Grok"
_GROK_WINDOW_SIDECAR = "for Grok Window"

# every surface renders {avoid} content inline, unconditionally
_AVOID_SIDECAR = "avoid"


# auxiliaries  #################################################################
def _claude_profile(affordances, identity_name):
    """
    :return: a ``RenderProfile`` whose ``variants`` carry only
            ``affordances`` and whose ``conditional_sidecars`` are those
            plus the surface's identity marker and the universal
            ``for Claude`` marker, each bracket-wrapped, then ``avoid`` --
            identity names are never registered variants, so they never
            belong in ``variants``
    :rtype: RenderProfile
    """
    marked = dict.fromkeys(
        affordances
        + ((identity_name,) if identity_name else ())
        + (_UNIVERSAL_SIDECAR,)
    )
    return RenderProfile(
        variants=affordances,
        conditional_sidecars=tuple("[{}]".format(name) for name in marked)
        + (_AVOID_SIDECAR,),
    )


# Main Entry Point  ############################################################
def register_builtin_render_profiles():
    """
    register the built-in affordances and the 8 built-in render profiles
    into ``render_profile_registry``, skipping any name already
    registered, so a repeated call stays idempotent instead of raising
    """
    register_builtin_affordances()

    builtins = (
        (
            "claude",
            _claude_profile(_CLAUDE_AFFORDANCES, None),
            "Anthropic Claude apps: chat, Cowork, Code, iOS",
        ),
        (
            "claude-vsc",
            _claude_profile(_VSC_AFFORDANCES, "for Claude VSC"),
            "Anthropic Claude Code extension for Microsoft Visual Studio"
            " Code",
        ),
        # no affordance variants (empty, not None, so affordance gating
        # stays on and Lack content renders), no Claude identity
        (
            "continue",
            RenderProfile(variants=(), conditional_sidecars=(_AVOID_SIDECAR,)),
            "Continue.dev rules",
        ),
        # the Hermes tool variants plus the image model, no Claude
        # affordance variants (so Claude-only Lacks render), plus the
        # Hermes identity marker
        (
            "hermes",
            RenderProfile(
                variants=_HERMES_AFFORDANCES,
                conditional_sidecars=tuple(
                    "[{}]".format(name) for name in _HERMES_AFFORDANCES
                )
                + ("[{}]".format(_HERMES_SIDECAR), _AVOID_SIDECAR),
            ),
            "Hermes Agents",
        ),
        # the image model alone, so every Claude-tool affordance renders its
        # Lack; no Claude identity
        (
            "comfy",
            RenderProfile(
                variants=("QwenImage",),
                conditional_sidecars=("[QwenImage]", _AVOID_SIDECAR),
            ),
            "Comfy Org ComfyUI image prompts",
        ),
        # the Codex tool variants plus git and the image model, no Claude
        # affordance variants (so Claude-only Lacks render), plus the
        # Codex identity marker
        (
            "codex",
            RenderProfile(
                variants=_CODEX_AFFORDANCES,
                conditional_sidecars=tuple(
                    "[{}]".format(name) for name in _CODEX_AFFORDANCES
                )
                + ("[{}]".format(_CODEX_SIDECAR), _AVOID_SIDECAR),
            ),
            "OpenAI Codex: CLI, IDE extension, app",
        ),
        # the Grok tool variants plus git and the image model, plus the Grok
        # identity marker
        (
            "grok",
            RenderProfile(
                variants=_GROK_AFFORDANCES,
                conditional_sidecars=tuple(
                    "[{}]".format(name) for name in _GROK_AFFORDANCES
                )
                + ("[{}]".format(_GROK_SIDECAR), _AVOID_SIDECAR),
            ),
            "xAI Grok terminal: grok",
        ),
        # git and the image model alone, plus both Grok identity markers
        (
            "grok-window",
            RenderProfile(
                variants=_GROK_WINDOW_AFFORDANCES,
                conditional_sidecars=tuple(
                    "[{}]".format(name) for name in _GROK_WINDOW_AFFORDANCES
                )
                + (
                    "[{}]".format(_GROK_SIDECAR),
                    "[{}]".format(_GROK_WINDOW_SIDECAR),
                    _AVOID_SIDECAR,
                ),
            ),
            "xAI Grok Agents Window",
        ),
    )

    for name, profile, remark in builtins:
        if name not in render_profile_registry:
            register_render_profile(name, profile, remark)


register_builtin_render_profiles()
