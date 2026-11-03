"""Classifies normalized completion failures."""

from collections.abc import Callable

from testSupport.harness.codex.transcript.codex_transcript_tool_completion_event import (
    CodexTranscriptToolCompletionEvent,
)

"""
solid-name: CodexToolFailureClassifier
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Classifies Codex completion failures from transport status and response errors.
"""


class CodexToolFailureClassifier:
    def __init__(
        self,
        decode_response: Callable[[str], tuple[object, int]],
        decode_errors: tuple[type[Exception], ...],
    ) -> None:
        self._decode_response = decode_response
        self._decode_errors = decode_errors

    def failed(self, event: CodexTranscriptToolCompletionEvent) -> bool:
        if event.is_error:
            return True
        start = event.result_text.find("{")
        if start < 0:
            return False
        try:
            result, _ = self._decode_response(event.result_text[start:])
        except self._decode_errors:
            return False
        return isinstance(result, dict) and "error" in result
