"""Writes the isolated checkout-plugin session configuration."""

import json
import shlex
from pathlib import Path

from defaults.constants import DEFAULT_TOOL_OUTPUT_TOKEN_LIMIT

"""
solid-name: CodexSessionConfigurationWriter
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Prepares isolated integration-session configuration.
"""


class CodexSessionConfigurationWriter:
    def __init__(self, python: str) -> None:
        self._python = python

    def write(self, codex_home: Path, plugin_root: Path) -> None:
        session_start_command = " ".join(
            [
                shlex.quote(self._python),
                shlex.quote(
                    str(plugin_root / "mcp-server" / "hooks" / "on_agent_start.py")
                ),
            ]
        )
        (codex_home / "config.toml").write_text(
            f"tool_output_token_limit = {DEFAULT_TOOL_OUTPUT_TOKEN_LIMIT}\n"
            f"log_dir = {json.dumps(str(codex_home / 'log'))}\n\n"
            "[features]\n"
            "plugins = true\n"
            "hooks = true\n\n"
            "[marketplaces.solid-coder]\n"
            'source_type = "local"\n'
            f"source = {json.dumps(str(plugin_root))}\n\n"
            '[plugins."solid-coder@solid-coder"]\n'
            "enabled = true\n\n"
            "[[hooks.SessionStart]]\n"
            'matcher = "startup|resume|clear|compact"\n\n'
            "[[hooks.SessionStart.hooks]]\n"
            'type = "command"\n'
            f"command = {json.dumps(session_start_command)}\n"
            "timeout = 1200\n",
            encoding="utf-8",
        )
