"""Reads review-stage timing and usage from typed Codex observations."""

from collections.abc import Callable
from datetime import datetime
from pathlib import Path

from testSupport.harness.codex.transcript.codex_token_usage import CodexTokenUsage
from testSupport.harness.codex.transcript.codex_transcript_prompt_event import (
    CodexTranscriptPromptEvent,
)
from testSupport.harness.codex.transcript.codex_transcript_timestamped_token_event import (
    CodexTranscriptTimestampedTokenEvent,
)
from testSupport.harness.codex_protocol.tool_call_event import CodexToolCallEvent
from testSupport.harness.codex_protocol.transcript_events import CodexTranscriptEvents
from testSupport.harness.review_comparison.review_comparison_stage_evidence import (
    ReviewComparisonStageEvidence,
)

"""
solid-name: CodexReviewStageEvidenceReader
solid-category: unit-test
solid-spec: [SPEC-036, SPEC-041, SPEC-077]
solid-description: Reports review-stage elapsed time and recorded cumulative token usage.
"""


class CodexReviewStageEvidenceReader:
    def __init__(
        self,
        collect: Callable[[Path], CodexTranscriptEvents],
        locate: Callable[[list[str], str, str, str], tuple[datetime, datetime]],
        select_usage: Callable[
            [list[CodexTranscriptTimestampedTokenEvent], datetime | None, datetime],
            CodexTokenUsage,
        ],
    ) -> None:
        self._collect = collect
        self._locate = locate
        self._select_usage = select_usage

    def read(
        self,
        transcript: Path,
        prompt_marker: str,
        completion_tool: str,
        completion_marker: str = "",
    ) -> ReviewComparisonStageEvidence:
        started_at, completed_at = self._locate(
            transcript.read_text(encoding="utf-8").splitlines(),
            prompt_marker,
            completion_tool,
            completion_marker,
        )
        usage = self._select_usage(
            self._collect(transcript).usage, started_at, completed_at
        )
        if not usage.available:
            raise RuntimeError(
                "Review completed before cumulative token usage was recorded"
            )
        return ReviewComparisonStageEvidence(
            elapsed_seconds=(completed_at - started_at).total_seconds(),
            token_usage=usage,
        )

    def startup(
        self,
        prompts: list[CodexTranscriptPromptEvent],
        starts: list[CodexToolCallEvent],
        usage: list[CodexTranscriptTimestampedTokenEvent],
    ) -> ReviewComparisonStageEvidence | None:
        if not prompts or not starts:
            return None
        return ReviewComparisonStageEvidence(
            elapsed_seconds=(
                starts[0].timestamp - prompts[0].timestamp
            ).total_seconds(),
            token_usage=self._select_usage(usage, None, starts[0].timestamp),
        )
