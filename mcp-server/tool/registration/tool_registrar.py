from collections.abc import Callable

from tool.registration.tool_registering import ToolRegistering
from tool.store.handler_storing import HandlerStoring
from tool.store.tool_metadata_recording import ToolMetadataRecording

"""
solid-name: ToolRegistrar
solid-category: service
solid-description: Registers tools with their configuration and behavior.
"""


class ToolRegistrar(ToolRegistering):
    def __init__(
        self,
        metadata: ToolMetadataRecording,
        handlers: HandlerStoring,
        enabled_tools: frozenset[str] | None = None,
    ) -> None:
        self._metadata = metadata
        self._handlers = handlers
        self._enabled_tools = enabled_tools

    def register(
        self,
        name: str,
        description: str,
        input_schema: dict,
        handler: Callable,
        meta: dict | None = None,
    ) -> None:
        if self._enabled_tools is not None and name not in self._enabled_tools:
            return
        self._metadata.add_metadata(name, description, input_schema, meta)
        self._handlers.add_handler(name, handler)
