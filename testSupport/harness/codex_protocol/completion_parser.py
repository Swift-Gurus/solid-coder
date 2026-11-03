"""Correlates typed Codex invocations and completion responses."""

from collections.abc import Callable, MutableMapping

from pydantic import ValidationError

from testSupport.harness.codex.transcript.codex_transcript_tool_completion_event import (
    CodexTranscriptToolCompletionEvent,
)
from testSupport.harness.codex_protocol.tool_call_event import CodexToolCallEvent
from testSupport.harness.codex_protocol.tool_output_event import CodexToolOutputEvent

CompletionParsing = Callable[
    [str, MutableMapping[str, CodexToolCallEvent], str],
    CodexTranscriptToolCompletionEvent | None,
]

"""
solid-name: CodexToolCompletionParser
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Correlates Codex tool invocations with their completion observations.
"""


class CodexToolCompletionParser:
    def __init__(
        self,
        complete: Callable[
            [CodexToolCallEvent, CodexToolOutputEvent, str],
            CodexTranscriptToolCompletionEvent,
        ],
    ) -> None:
        self._complete = complete

    def parse(
        self, line: str, calls: MutableMapping[str, CodexToolCallEvent], tool: str
    ) -> CodexTranscriptToolCompletionEvent | None:
        try:
            native = CodexTranscriptToolCompletionEvent.model_validate_json(line)
        except ValidationError:
            native = None
        if native is not None:
            return native if native.tool == tool else None
        try:
            call = CodexToolCallEvent.model_validate_json(line)
        except ValidationError:
            call = None
        if call is not None:
            calls[call.call_id] = call
            return None
        try:
            output = CodexToolOutputEvent.model_validate_json(line)
        except ValidationError:
            return None
        call = calls.pop(output.call_id, None)
        if call is None or not call.invokes(tool):
            return None
        return self._complete(call, output, tool)
