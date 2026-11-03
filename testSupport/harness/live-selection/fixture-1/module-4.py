"""Local transcript support for gate protocol isolation checks."""

import json
from types import SimpleNamespace
from unittest import TestCase

from testSupport.harness.codex_protocol.reader_factory import (
    CodexTranscriptReaderFactory,
)
from testSupport.harness.live_review.gate.live_gate_protocol_verification import (
    LiveGateProtocolVerification,
)

"""
solid-name: gate_with_transcript
solid-category: unit-test
solid-description: Provisions an isolated local gate transcript for protocol audit checks.
"""


def gate_with_transcript(tmp_path, mode, records):
    context = SimpleNamespace(
        llm=SimpleNamespace(backend="codex"),
        HEALTH_CHECK_MODE=mode,
        artifacts=tmp_path,
        assertions=TestCase(),
    )
    transcript = tmp_path / "codex-runtime/sessions/rollout-1.jsonl"
    transcript.parent.mkdir(parents=True)
    transcript.write_text("\n".join(json.dumps(record) for record in records))
    readers = CodexTranscriptReaderFactory()
    return LiveGateProtocolVerification(
        context,
        readers.make_completion_parser().parse,
        readers.make_failure_classifier().failed,
    )


"""
solid-name: completion
solid-category: unit-test
solid-description: Supplies native MCP completion records for local gate protocol checks.
"""


def completion(tool, text):
    return {
        "timestamp": "2026-10-27T00:00:00Z",
        "type": "event_msg",
        "payload": {
            "type": "mcp_tool_call_end",
            "invocation": {"tool": tool},
            "result": {"Ok": {"content": [{"type": "text", "text": text}]}},
        },
    }
