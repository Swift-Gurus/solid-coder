"""Builds normalized typed Codex completion observations."""

from collections.abc import Callable

from testSupport.harness.codex.transcript.codex_transcript_tool_completion_event import (
    CodexTranscriptToolCompletionEvent,
)
from testSupport.harness.codex_protocol.normalized_response import (
    NormalizedCodexToolResponse,
)
from testSupport.harness.codex_protocol.tool_call_event import CodexToolCallEvent
from testSupport.harness.codex_protocol.tool_output_event import CodexToolOutputEvent

"""
solid-name: CodexToolCompletionBuilder
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Produces consistent completion observations for correlated Codex calls and responses.
"""


class CodexToolCompletionBuilder:
    def __init__(
        self, normalize: Callable[[list[str]], NormalizedCodexToolResponse]
    ) -> None:
        self._normalize = normalize

    def complete(
        self, call: CodexToolCallEvent, output: CodexToolOutputEvent, tool: str
    ) -> CodexTranscriptToolCompletionEvent:
        response = self._normalize(output.texts)
        return CodexTranscriptToolCompletionEvent(
            timestamp=output.timestamp,
            tool=tool,
            result_text="\n".join(response.texts),
            call=call,
            is_error=response.is_error,
            response_confirmed=call.name != "exec" or response.has_mcp_response,
        )
