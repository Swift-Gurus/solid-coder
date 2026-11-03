"""Builds standalone Codex commands using the production MCP policy adapter."""

from pathlib import Path

from health.codex.codex_config_argument_building import CodexConfigArgumentBuilding

from testSupport.harness.session.live_session_request import LiveSessionRequest

"""
solid-name: CodexLiveSessionCommandBuilder
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Builds standalone Codex commands with configured tool restrictions and response budgets while preserving plugin setup.
"""


class CodexLiveSessionCommandBuilder:
    def __init__(self, config_arguments: CodexConfigArgumentBuilding) -> None:
        self._config_arguments = config_arguments

    def build(self, request: LiveSessionRequest, result_path: Path) -> list[str]:
        command = [
            "codex",
            "exec",
            "--json",
            "--dangerously-bypass-approvals-and-sandbox",
            "--dangerously-bypass-hook-trust",
            "--skip-git-repo-check",
            "--model",
            request.model,
            "--output-last-message",
            str(result_path),
            "-",
            "-c",
            f"tool_output_token_limit={request.tool_output_token_limit}",
        ]
        if request.mcp_config.strip():
            command.extend(
                self._config_arguments.build(
                    request.mcp_config,
                    allowed_tools=request.allowed_tools,
                    tool_output_token_limit=request.tool_output_token_limit,
                )
            )
        return command
