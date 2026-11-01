"""Reads review-stage timing and usage from a Codex rollout transcript."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from pydantic import ValidationError

from testSupport.harness.codex.transcript.codex_token_usage import CodexTokenUsage
from testSupport.harness.codex.transcript.codex_transcript_prompt_event import (
    CodexTranscriptPromptEvent,
)
from testSupport.harness.codex.transcript.codex_transcript_timestamped_token_event import (
    CodexTranscriptTimestampedTokenEvent,
)
from testSupport.harness.codex_protocol.completion_parser import (
    CodexToolCompletionParser,
)
from testSupport.harness.codex_protocol.tool_call_event import CodexToolCallEvent
from testSupport.harness.review_comparison.review_comparison_stage_evidence import (
    ReviewComparisonStageEvidence,
)

"""
solid-name: CodexReviewStageEvidenceReader
solid-category: test-support
solid-spec: [SPEC-036, SPEC-041]
solid-description: Measures a Codex review stage between its executed prompt and successful terminal MCP operation using cumulative transcript usage.
"""


class CodexReviewStageEvidenceReader:
    def read(
        self,
        transcript: Path,
        prompt_marker: str,
        completion_tool: str,
        completion_marker: str = "",
    ) -> ReviewComparisonStageEvidence:
        started_at: datetime | None = None
        parser = CodexToolCompletionParser()
        calls: dict[str, CodexToolCallEvent] = {}
        lines = transcript.read_text(encoding="utf-8").splitlines()
        for line in lines:
            if not line.strip():
                continue
            if started_at is None:
                started_at = self._prompt_start(line, prompt_marker)
                if started_at is None:
                    continue
            completed_at = self._completion(
                line,
                completion_tool,
                completion_marker,
                parser,
                calls,
            )
            if completed_at is not None:
                usage = self._usage_through(lines, started_at, completed_at)
                if not usage.available:
                    raise RuntimeError(
                        "Review completed before cumulative token usage was recorded"
                    )
                return ReviewComparisonStageEvidence(
                    elapsed_seconds=(completed_at - started_at).total_seconds(),
                    token_usage=usage,
                )
        raise RuntimeError("Codex transcript contains no complete review stage")

    @staticmethod
    def _prompt_start(line: str, marker: str) -> datetime | None:
        try:
            event = CodexTranscriptPromptEvent.model_validate_json(line)
        except ValidationError:
            return None
        return event.timestamp if marker in event.prompt else None

    @staticmethod
    def _usage_through(
        lines: list[str],
        started_at: datetime,
        completed_at: datetime,
    ) -> CodexTokenUsage:
        usage = CodexTokenUsage.unavailable()
        for line in lines:
            try:
                event = CodexTranscriptTimestampedTokenEvent.model_validate_json(line)
            except ValidationError:
                continue
            if started_at <= event.timestamp <= completed_at:
                usage = event.token_usage
        return usage

    @staticmethod
    def _completion(
        line: str,
        tool: str,
        marker: str,
        parser: CodexToolCompletionParser,
        calls: dict[str, CodexToolCallEvent],
    ) -> datetime | None:
        event = parser.parse(line, calls, tool)
        if event is None or parser.failed(event) or marker not in event.result_text:
            return None
        return event.timestamp
