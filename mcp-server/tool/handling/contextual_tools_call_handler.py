"""Gives a tool handler access to the current request's metadata."""

from tool.handling.request_tool_metadata import RequestToolMetadata
from tool.handling.tools_call_handling import ToolsCallHandling

"""
solid-name: ContextualToolsCallHandler
solid-category: decorator
solid-spec: [SPEC-081]
solid-description: Scopes metadata while processing an MCP tool request.
"""


class ContextualToolsCallHandler(ToolsCallHandling):
    def __init__(
        self, delegate: ToolsCallHandling, metadata: RequestToolMetadata
    ) -> None:
        self._delegate = delegate
        self._metadata = metadata

    def handle(self, name: str, arguments: dict, meta: dict | None) -> dict:
        with self._metadata.bind(meta):
            return self._delegate.handle(name, arguments, meta)
