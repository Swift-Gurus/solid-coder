"""Groups typed transcript observations in source order."""

from dataclasses import dataclass

from testSupport.harness.codex.transcript.codex_transcript_prompt_event import (
    CodexTranscriptPromptEvent,
)
from testSupport.harness.codex.transcript.codex_transcript_timestamped_token_event import (
    CodexTranscriptTimestampedTokenEvent,
)
from testSupport.harness.codex_protocol.tool_call_event import CodexToolCallEvent
from testSupport.harness.codex_protocol.tool_output_event import CodexToolOutputEvent

"""
solid-name: CodexTranscriptEvents
solid-category: model
solid-spec: [SPEC-077]
solid-description: Carries ordered typed transcript calls, responses, prompts and usage.
"""


@dataclass(frozen=True)
class CodexTranscriptEvents:
    calls: list[CodexToolCallEvent]
    outputs: list[CodexToolOutputEvent]
    prompts: list[CodexTranscriptPromptEvent]
    usage: list[CodexTranscriptTimestampedTokenEvent]
