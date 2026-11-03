"""Writes normalized timing and token evidence for a captured session."""

from collections.abc import Callable
from pathlib import Path

from testSupport.harness.codex.transcript.codex_token_usage import CodexTokenUsage
from testSupport.harness.review_comparison.review_comparison_stage_evidence import (
    ReviewComparisonStageEvidence,
)

"""
solid-name: CodexExecutionEvidenceWriter
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Records integration-session timing and cumulative usage while making missing capture explicit.
"""


class CodexExecutionEvidenceWriter:
    def __init__(self, usage: Callable[[Path], CodexTokenUsage]) -> None:
        self._usage = usage

    def write(
        self,
        artifact_directory: Path,
        elapsed_seconds: float,
        require_transcript: bool = True,
    ) -> None:
        transcripts = sorted(
            (artifact_directory / "codex-runtime" / "sessions").rglob("*.jsonl")
        )
        if not transcripts and require_transcript:
            raise RuntimeError("Codex session preserved no rollout transcript")
        evidence = ReviewComparisonStageEvidence(
            elapsed_seconds=elapsed_seconds,
            token_usage=self._usage(transcripts[-1])
            if transcripts
            else CodexTokenUsage.unavailable(),
        )
        (artifact_directory / "full-run-evidence.json").write_text(
            evidence.model_dump_json(indent=2),
            encoding="utf-8",
        )
