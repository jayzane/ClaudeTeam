"""Oh My Pi (omp) adapter.

CLI: `omp` — oh-my-pi/pi-coding-agent.  Interactive mode is
`omp launch` (not bare `omp`, which treats flags as positional
MESSAGES and exits immediately).
Install: `bun install -g @oh-my-pi/pi-coding-agent` (or via omp's own install)
Auth: env / provider config (ANTHROPIC_API_KEY, OPENAI_API_KEY, GEMINI_API_KEY, etc.)

Ink-based TUI, same as Claude Code / Codex / Qwen.  Model selection is
via env (PI_SMOL_MODEL / PI_SLOW_MODEL / PI_PLAN_MODEL) or provider
default, not argv — so the `model` parameter is accepted for symmetry
but not wired to a flag.
"""
from __future__ import annotations

import os
import shlex

from .base import CliAdapter, MULTILINE_SUBMIT_KEYS, SPINNER_CHARS




class OhMyPiAdapter(CliAdapter):
    def spawn_cmd(self, agent: str, model: str) -> str:
        # omp reads API keys from env only (no config file fallback).
        # Tmux pane inherits a stripped env — propagate keys explicitly
        # so omp can authenticate. Only ANTHROPIC_API_KEY is forwarded
        # here; if a different provider is needed, add the corresponding
        # env var (OPENAI_API_KEY, GEMINI_API_KEY, etc.) below.
        api_key = os.environ.get("ANTHROPIC_API_KEY")
        key_prefix = (f"ANTHROPIC_API_KEY={shlex.quote(api_key)} "
                      if api_key else "")
        # omp has no --name flag; tag agent identity via env so
        # /proc and log-parsers can correlate output with which pane.
        # Must use `omp launch` (not bare `omp`) — top-level `omp`
        # treats unknown flags as positional MESSAGES and exits.
        # Do NOT add `--mode text` — it causes omp to exit immediately
        # in tmux (text mode doesn't work from a terminal). The default
        # TUI works fine and renders its π prompt for input.
        # --approval-mode yolo  auto-approves all tool calls (required
        #                       for unattended tmux pane operation).
        # Must NOT include --no-session or -p/--print — the pane needs
        # omp to stay alive in interactive mode so identity text can be
        # injected and messages delivered. --no-session makes it exit
        # immediately on launch; -p makes it one-shot and exit.
        return (
            f"OMP_AGENT_NAME={shlex.quote(agent)} "
            f"{key_prefix}"
            f"omp launch --approval-mode yolo"
        )

    def ready_markers(self) -> list[str]:
        # `"omp v"` matches startup banner (`╭─── omp v15.8.0 ────`)
        # without matching the spawn-command text.
        # `"> "` appears in the TUI status bar (π prompt).
        # `"Oh My Pi"` matches first-launch welcome banner.
        return ["omp v", "> ", "Oh My Pi"]

    def busy_markers(self) -> list[str]:
        return [
            *SPINNER_CHARS,
            "Thinking", "Running tool", "Calling", "Processing",
        ]

    def process_name(self) -> str:
        # omp is a Bun runtime process; /proc/.../comm is "bun"
        return "bun"

    def interrupt_key(self) -> str:
        # omp uses Escape instead of Ctrl-C to cancel/interrupt current
        # operation (unlike most Ink-based CLIs).
        return "Escape"

    def submit_keys(self) -> list[str]:
        # Ink-based UI, same submit pattern as Codex / Kimi / Gemini
        return list(MULTILINE_SUBMIT_KEYS)

    def rate_limit_markers(self) -> list[str]:
        return [
            "rate limit",
            "quota exceeded",
            "429",
            "rate_limit",
            "Too Many Requests",
        ]
