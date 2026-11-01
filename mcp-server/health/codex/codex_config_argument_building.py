"""Defines conversion of MCP configuration into Codex CLI arguments."""

from typing import Protocol

from defaults.constants import DEFAULT_TOOL_OUTPUT_TOKEN_LIMIT

"""
solid-name: CodexConfigArgumentBuilding
solid-category: abstraction
solid-description: Contract for translating health-session configuration into Codex command arguments.
solid-tags: [hook, llm]
"""


class CodexConfigArgumentBuilding(Protocol):
    def build(
        self,
        mcp_config: str,
        *,
        allowed_tools: str = "",
        tool_output_token_limit: int = DEFAULT_TOOL_OUTPUT_TOKEN_LIMIT,
    ) -> list[str]: ...
