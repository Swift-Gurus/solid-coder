"""Builds client tool completion records for cold Stop tests."""

import json
from pathlib import Path

"""
solid-name: CodexFlowTranscript
solid-category: unit-test
solid-description: Supplies recorded Codex completion events for workflow Stop tests.
"""


class CodexFlowTranscript:
    def __init__(self, path: Path) -> None:
        self.path = path

    def append(self, run_id: str, **outcome) -> None:
        item = {
            "type": "McpToolCall",
            "server": "solid-coder-flow-engine",
            "tool": "flow_next",
            "arguments": {"run_id": run_id},
            "status": "failed",
            **outcome,
        }
        with self.path.open("a", encoding="utf-8") as stream:
            stream.write(
                json.dumps(
                    {
                        "type": "event_msg",
                        "payload": {"type": "item_completed", "item": item},
                    }
                )
                + "\n"
            )
