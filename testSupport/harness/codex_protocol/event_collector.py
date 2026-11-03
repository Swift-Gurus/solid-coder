"""Collects typed transcript event groups."""

from collections.abc import Callable
from pathlib import Path

from testSupport.harness.codex.transcript.codex_transcript_prompt_event import (
    CodexTranscriptPromptEvent,
)
from testSupport.harness.codex.transcript.codex_transcript_timestamped_token_event import (
    CodexTranscriptTimestampedTokenEvent,
)
from testSupport.harness.codex_protocol.tool_call_event import CodexToolCallEvent
from testSupport.harness.codex_protocol.tool_output_event import CodexToolOutputEvent
from testSupport.harness.codex_protocol.transcript_events import CodexTranscriptEvents

"""
solid-name: CodexTranscriptEventCollector
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Collects ordered transcript observations by event responsibility.
"""


class CodexTranscriptEventCollector:
    def __init__(
        self,
        decode_calls: Callable[[list[str]], list[CodexToolCallEvent]],
        decode_outputs: Callable[[list[str]], list[CodexToolOutputEvent]],
        decode_prompts: Callable[[list[str]], list[CodexTranscriptPromptEvent]],
        decode_usage: Callable[[list[str]], list[CodexTranscriptTimestampedTokenEvent]],
    ) -> None:
        self._decode_calls = decode_calls
        self._decode_outputs = decode_outputs
        self._decode_prompts = decode_prompts
        self._decode_usage = decode_usage

    def collect(self, transcript: Path) -> CodexTranscriptEvents:
        lines = [
            line
            for line in transcript.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        return CodexTranscriptEvents(
            calls=self._decode_calls(lines),
            outputs=self._decode_outputs(lines),
            prompts=self._decode_prompts(lines),
            usage=self._decode_usage(lines),
        )
