"""Locates successful review intervals in ordered Codex transcripts."""

from collections.abc import Callable
from datetime import datetime

from testSupport.harness.codex.transcript.codex_transcript_prompt_event import (
    CodexTranscriptPromptEvent,
)
from testSupport.harness.codex.transcript.codex_transcript_tool_completion_event import (
    CodexTranscriptToolCompletionEvent,
)
from testSupport.harness.codex_protocol.completion_parser import CompletionParsing
from testSupport.harness.codex_protocol.tool_call_event import CodexToolCallEvent

"""
solid-name: CodexReviewStageBoundaryReader
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Identifies a review interval from its matching prompt through successful terminal completion.
"""


class CodexReviewStageBoundaryReader:
    def __init__(
        self,
        read_prompts: Callable[[list[str]], list[CodexTranscriptPromptEvent]],
        parse: CompletionParsing,
        failed: Callable[[CodexTranscriptToolCompletionEvent], bool],
    ) -> None:
        self._read_prompts = read_prompts
        self._parse = parse
        self._failed = failed

    def locate(
        self,
        lines: list[str],
        prompt_marker: str,
        completion_tool: str,
        completion_marker: str,
    ) -> tuple[datetime, datetime]:
        started_at: datetime | None = None
        calls: dict[str, CodexToolCallEvent] = {}
        for line in lines:
            if not line.strip():
                continue
            if started_at is None:
                prompts = self._read_prompts([line])
                started_at = next(
                    (
                        prompt.timestamp
                        for prompt in prompts
                        if prompt_marker in prompt.prompt
                    ),
                    None,
                )
                if started_at is None:
                    continue
            completion = self._parse(line, calls, completion_tool)
            if (
                completion is not None
                and not self._failed(completion)
                and completion_marker in completion.result_text
            ):
                return started_at, completion.timestamp
        raise RuntimeError("Codex transcript contains no complete review stage")
