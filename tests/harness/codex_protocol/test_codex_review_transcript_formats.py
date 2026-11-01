"""Checks review submission and timing evidence across Codex event formats."""

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "testSupport/harness"))

from testSupport.harness.codex.transcript.codex_health_review_transcript_reader import (
    CodexHealthReviewTranscriptReader,
)
from testSupport.harness.codex.transcript.codex_review_stage_evidence_reader import (
    CodexReviewStageEvidenceReader,
)
from testSupport.harness.codex_protocol.javascript_arguments_parser import (
    JavaScriptArgumentsParser,
)


@pytest.mark.parametrize("fixture", [1, 2, 3])
def test_submission_reader_preserves_attempts_and_metadata(tmp_path, fixture):
    source = ROOT / f"testSupport/harness/codex-transcripts/fixture-{fixture}.jsonl"
    (tmp_path / "rollout.jsonl").write_bytes(source.read_bytes())

    submissions = CodexHealthReviewTranscriptReader().read(tmp_path)

    assert [entry.successful for entry in submissions] == [False, True]
    assert {entry.file_name for entry in submissions} == {"ReviewTarget.swift"}
    assert all(entry.principle_names == frozenset({"testing"}) for entry in submissions)


@pytest.mark.parametrize("fixture", [1, 2, 3])
def test_stage_reader_ends_at_successful_response_and_uses_usage_at_completion(fixture):
    transcript = ROOT / f"testSupport/harness/codex-transcripts/fixture-{fixture}.jsonl"

    evidence = CodexReviewStageEvidenceReader().read(
        transcript, "You are a SOLID code quality gate", "submit_batch_findings"
    )

    assert evidence.elapsed_seconds == 8
    assert evidence.token_usage.total_tokens == 20


def test_unmatched_outputs_and_quoted_tool_names_are_not_submissions(tmp_path):
    source = ROOT / "testSupport/harness/codex-transcripts/fixture-4.jsonl"
    (tmp_path / "rollout.jsonl").write_bytes(source.read_bytes())

    assert CodexHealthReviewTranscriptReader().read(tmp_path) == []
    with pytest.raises(RuntimeError, match="no complete review stage"):
        CodexReviewStageEvidenceReader().read(
            source, "You are a SOLID code quality gate", "submit_batch_findings"
        )


def test_error_result_is_a_failed_attempt_and_does_not_complete_stage(tmp_path):
    source = ROOT / "testSupport/harness/codex-transcripts/fixture-5.jsonl"
    (tmp_path / "rollout.jsonl").write_bytes(source.read_bytes())

    submissions = CodexHealthReviewTranscriptReader().read(tmp_path)

    assert len(submissions) == 1
    assert not submissions[0].successful
    with pytest.raises(RuntimeError, match="no complete review stage"):
        CodexReviewStageEvidenceReader().read(
            source, "You are a SOLID code quality gate", "submit_batch_findings"
        )


def test_unresolved_exec_arguments_fail_explicitly(tmp_path):
    source = ROOT / "testSupport/harness/codex-transcripts/fixture-6.jsonl"
    (tmp_path / "rollout.jsonl").write_bytes(source.read_bytes())

    with pytest.raises(RuntimeError, match="Unresolved JavaScript"):
        CodexHealthReviewTranscriptReader().read(tmp_path)


@pytest.mark.parametrize("fixture", [7, 8, 9])
def test_data_built_with_javascript_is_read_without_execution(tmp_path, fixture):
    source = ROOT / f"testSupport/harness/codex-transcripts/fixture-{fixture}.jsonl"
    (tmp_path / "rollout.jsonl").write_bytes(source.read_bytes())

    submissions = CodexHealthReviewTranscriptReader().read(tmp_path)

    assert len(submissions) == 1
    assert submissions[0].file_name == "ReviewTarget.swift"
    assert submissions[0].principle_names == frozenset({"testing"})
    assert submissions[0].successful


@pytest.mark.parametrize("fixture", [10, 11])
def test_executable_or_mutating_argument_builders_are_rejected(fixture):
    source = ROOT / f"testSupport/harness/codex-transcripts/fixture-{fixture}.js"

    with pytest.raises(RuntimeError, match="Unsupported JavaScript"):
        JavaScriptArgumentsParser().parse(source.read_text(), "submit_batch_findings")
