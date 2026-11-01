"""Resolves concrete tool selections against configured MCP server identities."""

from collections.abc import Callable

"""
solid-name: CodexMcpToolSelector
solid-category: service
solid-description: Validates MCP tool selections and resolves configured server identities for a Codex session.
"""


class CodexMcpToolSelector:
    def __init__(
        self,
        namespace: Callable[[str], str],
        valid_tool: Callable[[str], object | None],
    ) -> None:
        self._namespace = namespace
        self._valid_tool = valid_tool

    def select(
        self, servers: list[str], allowed_tools: str
    ) -> dict[str, list[str]] | None:
        if not allowed_tools.strip():
            return None
        normalized: dict[str, str] = {}
        for server in servers:
            alias = self._namespace(server).removeprefix("mcp__")
            if alias in normalized:
                raise ValueError(
                    f"MCP namespace collision: {normalized[alias]} and {server}"
                )
            normalized[alias] = server
        aliases = {**normalized, **{server: server for server in servers}}
        selected: dict[str, list[str]] = {server: [] for server in servers}
        for token in allowed_tools.split(","):
            token = token.strip()
            if not token.startswith("mcp__"):
                continue
            parts = token.split("__")
            if len(parts) != 3 or not parts[1] or not self._valid_tool(parts[2]):
                raise ValueError(f"Malformed MCP selector: {token}")
            server = aliases.get(parts[1])
            if server is None:
                raise ValueError(
                    f"Selected MCP server is unknown or unconfigured: {parts[1]}"
                )
            if parts[2] not in selected[server]:
                selected[server].append(parts[2])
        return selected
