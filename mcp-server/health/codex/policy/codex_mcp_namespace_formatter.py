"""Formats configured server identities for Codex MCP namespaces."""

from collections.abc import Callable

"""
solid-name: CodexMcpNamespaceFormatter
solid-category: utility
solid-description: Produces Codex-compatible MCP server namespaces.
"""


class CodexMcpNamespaceFormatter:
    def __init__(self, replace_invalid: Callable[[str, str], str]) -> None:
        self._replace_invalid = replace_invalid

    def format(self, server: str) -> str:
        return "mcp__" + self._replace_invalid("_", server)
