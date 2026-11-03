"""Reads typed workflow-call and discovery evidence from Codex transcripts."""

from collections.abc import Callable
from pathlib import Path

from testSupport.harness.codex.transcript.codex_transcript_prompt_event import (
    CodexTranscriptPromptEvent,
)
from testSupport.harness.codex.transcript.codex_transcript_timestamped_token_event import (
    CodexTranscriptTimestampedTokenEvent,
)
from testSupport.harness.codex.transcript.codex_transcript_tool_completion_event import (
    CodexTranscriptToolCompletionEvent,
)
from testSupport.harness.codex_protocol.evidence import CodexProtocolEvidence
from testSupport.harness.codex_protocol.normalized_response import (
    NormalizedCodexToolResponse,
)
from testSupport.harness.codex_protocol.tool_call_event import CodexToolCallEvent
from testSupport.harness.codex_protocol.tool_output_event import CodexToolOutputEvent
from testSupport.harness.codex_protocol.transcript_events import CodexTranscriptEvents
from testSupport.harness.review_comparison.review_comparison_stage_evidence import (
    ReviewComparisonStageEvidence,
)

"""
solid-name: CodexProtocolReader
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Derives workflow invocation, discovery, failure and unanswered-call evidence.
"""


class CodexProtocolReader:
    def __init__(
        self,
        collect: Callable[[Path], CodexTranscriptEvents],
        complete: Callable[
            [CodexToolCallEvent, CodexToolOutputEvent, str],
            CodexTranscriptToolCompletionEvent,
        ],
        failed: Callable[[CodexTranscriptToolCompletionEvent], bool],
        normalize: Callable[[list[str]], NormalizedCodexToolResponse],
        startup: Callable[
            [
                list[CodexTranscriptPromptEvent],
                list[CodexToolCallEvent],
                list[CodexTranscriptTimestampedTokenEvent],
            ],
            ReviewComparisonStageEvidence | None,
        ],
    ) -> None:
        self._collect = collect
        self._complete = complete
        self._failed = failed
        self._normalize = normalize
        self._startup = startup

    def read(self, transcript: Path) -> CodexProtocolEvidence:
        events = self._collect(transcript)
        calls, outputs = events.calls, events.outputs
        discovery_ids = [call.call_id for call in calls if "ALL_TOOLS" in call.input]
        workflow_calls = [
            (call, tool)
            for call in calls
            for tool in ("flow_start", "flow_next")
            if call.invokes(tool, namespace="mcp__solid_coder_flow_engine")
        ]
        starts = [call for call, tool in workflow_calls if tool == "flow_start"]
        nexts = [call for call, tool in workflow_calls if tool == "flow_next"]
        flow_call_ids = {call.call_id for call, _ in workflow_calls}
        completions = [
            self._complete(call, output, tool)
            for call, tool in workflow_calls
            for output in outputs
            if call.call_id == output.call_id
        ]
        failed_ids = {
            output.call_id
            for output in outputs
            if self._normalize(output.texts).is_error
        }
        failed_ids.update(
            completion.call.call_id
            for completion in completions
            if self._failed(completion)
        )
        successful_ids = {
            completion.call.call_id
            for completion in completions
            if completion.response_confirmed
            and completion.call.call_id not in failed_ids
        }
        return CodexProtocolEvidence(
            transcript_path=str(transcript),
            discovery_call_ids=discovery_ids,
            discovery_output_characters=sum(
                len(text)
                for output in outputs
                if output.call_id in discovery_ids
                for text in output.texts
            ),
            startup=self._startup(events.prompts, starts, events.usage),
            flow_start_attempts=len(starts),
            flow_next_attempts=len(nexts),
            successful_flow_start_call_ids=[
                call.call_id for call in starts if call.call_id in successful_ids
            ],
            successful_flow_next_call_ids=[
                call.call_id for call in nexts if call.call_id in successful_ids
            ],
            failed_calls=[output for output in outputs if output.call_id in failed_ids],
            unanswered_call_ids=[
                call.call_id
                for call in calls
                if not any(output.call_id == call.call_id for output in outputs)
            ],
            user_prompts=[event.prompt for event in events.prompts],
            flow_outputs=[
                text
                for output in outputs
                if output.call_id in flow_call_ids
                for text in output.texts
            ],
        )
