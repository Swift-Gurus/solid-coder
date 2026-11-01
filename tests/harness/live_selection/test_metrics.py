"""Verifies per-case measurements from saved fixtures without calling models."""

import json
from pathlib import Path

import pytest

from testSupport.harness.live_selection.metrics import (
    LiveCaseMeasurements,
    record_artifact_directory,
)
from testSupport.harness.principle.harness_factory import HookUtilsTomlLoader
from testSupport.harness.profiles.model_profile_loader import ModelProfileLoader

ROOT = Path(__file__).resolve().parents[3]


@pytest.fixture
def profile():
    return ModelProfileLoader(ROOT, HookUtilsTomlLoader()).load("codex")


def test_codex_usage_and_turns_deduplicate_transcript_copies(tmp_path, profile):
    source = (
        ROOT / "testSupport/harness/codex-transcripts/fixture-1.jsonl"
    ).read_text()
    first = tmp_path / "original"
    second = tmp_path / "preserved"
    first.mkdir()
    second.mkdir()
    (first / "rollout-1.jsonl").write_text(source)
    (second / "rollout-1.jsonl").write_text(source)
    measurement = LiveCaseMeasurements("fixture-1", profile, tmp_path / "reports")
    with measurement:
        record_artifact_directory(first)
        record_artifact_directory(second)
    result = json.loads(measurement.path.read_text())
    assert result["token_usage"]["total_tokens"] == 60
    assert result["model_turns"] == 3
    assert len(result["sessions"]) == 1


def test_claude_native_usage_and_turn_count(tmp_path, profile):
    directory = tmp_path / "session"
    directory.mkdir()
    (directory / "claude-result.json").write_text(
        json.dumps(
            {
                "type": "result",
                "session_id": "fixture-1",
                "num_turns": 2,
                "usage": {
                    "input_tokens": 10,
                    "output_tokens": 4,
                    "cache_read_input_tokens": 5,
                    "cache_creation_input_tokens": 3,
                },
            }
        )
    )
    measurement = LiveCaseMeasurements("fixture-1", profile, tmp_path / "reports")
    with measurement:
        record_artifact_directory(directory)
    assert measurement.data["token_usage"]["total_tokens"] == 22
    assert measurement.data["model_turns"] == 2


def test_failure_still_preserves_time_and_unavailable_usage(tmp_path, profile):
    measurement = LiveCaseMeasurements("fixture-1", profile, tmp_path / "reports")
    measurement.status = "failed"
    with pytest.raises(RuntimeError, match="fixture failure"), measurement:
        raise RuntimeError("fixture failure")
    result = json.loads(measurement.path.read_text())
    assert result["status"] == "failed"
    assert result["elapsed_seconds"] >= 0
    assert result["token_usage"] is None
    assert result["model_turns"] is None
    assert result["unavailable_reason"]


def test_profile_scope_restores_after_failure(tmp_path, profile):
    loader = ModelProfileLoader(tmp_path, HookUtilsTomlLoader())
    with (
        pytest.raises(RuntimeError, match="fixture failure"),
        ModelProfileLoader.use_profile(profile),
    ):
        assert loader.load("not-a-real-profile") is profile
        raise RuntimeError("fixture failure")
    with pytest.raises(RuntimeError, match="Model profile not found"):
        loader.load("not-a-real-profile")
