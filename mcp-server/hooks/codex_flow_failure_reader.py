"""Reads the latest matching native Codex flow tool completion."""

from codex_flow_failure_reading import CodexFlowFailureReading
from hooks.notifications.slack_notify import JSONLParsing
from tool.result_error_codes import HANDLER_FAILURE

"""
solid-name: CodexFlowFailureReader
solid-category: service
solid-description: Identifies escaped handler and client transport failures from trusted Codex completion records.
"""


class CodexFlowFailureReader(CodexFlowFailureReading):
    def __init__(self, transcript: JSONLParsing) -> None:
        self._transcript = transcript

    def has_failure(self, path: str, run_id: str) -> bool:
        try:
            records = self._transcript.messages(path)
        except (OSError, UnicodeError):
            return False
        for record in reversed(records):
            match record:
                case {
                    "type": "event_msg",
                    "payload": {
                        "type": "item_completed",
                        "item": {
                            "type": "McpToolCall",
                            "server": "solid-coder-flow-engine",
                            "tool": "flow_next",
                            "arguments": {"run_id": call_run_id},
                        } as item,
                    },
                } if call_run_id == run_id:
                    return self._is_fatal(item)
        return False

    def _is_fatal(self, item: dict) -> bool:
        if item.get("status") != "failed":
            return False
        result = item.get("result")
        if result is None:
            return isinstance(item.get("error"), dict)
        match result:
            case {"isError": True, "structuredContent": {"code": code}}:
                return code == HANDLER_FAILURE
            case _:
                return False
