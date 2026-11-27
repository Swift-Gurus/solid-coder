from collections.abc import Callable

from pydantic import ValidationError

from testSupport.harness.codex.transcript.codex_transcript_tool_completion_event import (
    CodexTranscriptToolCompletionEvent,
)
from testSupport.harness.codex_protocol.completion_parser import (
    CompletionParsing,
)
from testSupport.harness.codex_protocol.tool_call_event import CodexToolCallEvent

"""
solid-name: LiveGateProtocolVerification
solid-category: unit-test
solid-spec: [SPEC-039]
solid-description: Verifies live review tool routing and completion.
"""


class LiveGateProtocolVerification:
    def __init__(
        self,
        case,
        parse: CompletionParsing,
        failed: Callable[[CodexTranscriptToolCompletionEvent], bool],
    ) -> None:
        self._case = case
        self._parse = parse
        self._failed = failed

    def verify(self) -> None:
        case = self._case
        if case.llm.backend != "codex":
            return
        transcripts = list(
            (case.artifacts / "codex-runtime/sessions").rglob("rollout-*.jsonl")
        )
        case.assertions.assertEqual(
            len(transcripts), 1, "Expected one captured gate session"
        )
        forbidden = (
            ["submit_batch_findings"]
            if case.HEALTH_CHECK_MODE == "workflow"
            else ["flow_start", "flow_next"]
        )
        calls = {}
        terminal_tool = (
            "flow_next"
            if case.HEALTH_CHECK_MODE == "workflow"
            else "submit_batch_findings"
        )
        fix_tools = (
            ("load_fix_for_violation", "submit_fix")
            if case.HEALTH_CHECK_MODE == "legacy"
            else ()
        )
        completed = False
        for line in transcripts[0].read_text().splitlines():
            try:
                call = CodexToolCallEvent.model_validate_json(line)
            except ValidationError:
                call = None
            if call is not None:
                case.assertions.assertFalse(
                    completed and not any(call.invokes(tool) for tool in fix_tools),
                    f"Tool called after review completion: {call.name}",
                )
                case.assertions.assertFalse(
                    any(call.invokes(tool) for tool in forbidden),
                    f"Unexpected review tool: {call.name}",
                )
            try:
                native = CodexTranscriptToolCompletionEvent.model_validate_json(line)
            except ValidationError:
                native = None
            if native is not None:
                case.assertions.assertNotIn(native.tool, forbidden)
                case.assertions.assertFalse(
                    completed and native.tool not in fix_tools,
                    f"Tool completed after review completion: {native.tool}",
                )
            response = self._parse(line, calls, terminal_tool)
            if response is not None and not self._failed(response):
                completed = (
                    case.HEALTH_CHECK_MODE == "legacy"
                    or "Flow complete." in response.result_text
                )
        case.assertions.assertTrue(
            completed, "Captured session never completed its review protocol"
        )
