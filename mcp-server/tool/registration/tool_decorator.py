"""
solid-name: ToolDecorator
solid-category: service
solid-description: Registers tool functions as MCP tools.
"""

from collections.abc import Callable
from typing import Any

from tool.registration.tool_registering import ToolRegistering
from transport.mcp_server_registering import MCPServerRegistering


class ToolDecorator(MCPServerRegistering):
    def __init__(self, registrar: ToolRegistering) -> None:
        self._registrar = registrar

    def tool(
        self, name: str, description: str, input_schema: dict, meta: dict | None = None
    ) -> Any:
        def decorator(fn: Callable) -> Callable:
            self._registrar.register(name, description, input_schema, fn, meta)
            return fn

        return decorator
