"""
solid-name: ToolsCallHandler
solid-category: service
solid-description: Executes tool invocation requests and returns their results with error handling.
"""

import json

from tool.formatting.tool_result_formatting import ToolResultFormatting
from tool.handling.tools_call_handling import ToolsCallHandling
from tool.result_error_codes import HANDLER_FAILURE
from tool.store.handler_storing import HandlerStoring
from transport.call_meta_providing import CallMetaProviding


class ToolsCallHandler(ToolsCallHandling, CallMetaProviding):
    def __init__(
        self, handlers: HandlerStoring, result_formatter: ToolResultFormatting
    ) -> None:
        self._handlers = handlers
        self._result_formatter = result_formatter
        self._current_call_meta: dict = {}

    def get_current_call_meta(self) -> dict:
        return self._current_call_meta

    def handle(self, name: str, arguments: dict, meta: dict | None) -> dict:
        self._current_call_meta = meta or {}
        handler = self._handlers.get(name)
        if handler is None:
            raise LookupError(f"Unknown tool: {name}")
        try:
            return self._result_formatter.format(handler(**arguments))
        except Exception as e:  # noqa: BLE001 — MCP boundary serializes arbitrary registered-handler failures as explicit error responses.
            return {
                "content": [{"type": "text", "text": json.dumps({"error": str(e)})}],
                "structuredContent": {"code": HANDLER_FAILURE, "error": str(e)},
                "isError": True,
            }
