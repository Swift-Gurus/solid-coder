"""Exercises client-reported errors through the production Stop process."""

import sys
from pathlib import Path

import pytest

_ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(_ROOT / "testSupport/integration-tests/hooks/stop"))

from codex_flow_transcript import CodexFlowTranscript
from isolated_stop_fixture import create_isolated_stop_case  # noqa: F401 — registers fixture.

"""
solid-name: TestIsolatedStopTransportFailure
solid-category: unit-test
solid-description: Verifies isolated reviewer stopping after a client-observed flow-engine failure.
"""


class TestIsolatedStopTransportFailure:
    @pytest.mark.parametrize(
        "failure",
        [
            {"error": {"message": "fixture connection closed"}},
            {"error": {"message": ""}},
            {
                "result": {
                    "isError": True,
                    "structuredContent": {
                        "code": "solid-coder.handler-failure",
                        "error": "fixture rendering failed",
                    },
                }
            },
        ],
    )
    def test_fatal_call_releases_stop_without_changing_run(
        self, isolated_stop_case, tmp_path, failure
    ):
        case = isolated_stop_case
        case.flow.flow_start(case.workflow)
        started = case.flow.flow_start(case.workflow, isolated=True)
        transcript = CodexFlowTranscript(tmp_path / "rollout.jsonl")
        transcript.append(started.run_id, **failure)
        events_path = case.isolated_runs / started.run_id / "events.jsonl"
        before = events_path.read_bytes()

        assert case.client.stop(started.run_id, transcript=transcript.path) == {}
        assert (
            case.client.stop(started.run_id, repeated=True, transcript=transcript.path)
            == {}
        )
        assert events_path.read_bytes() == before
        assert case.flow.flow_status(started.run_id).status == "in_progress"
        assert case.flow.flow_status().status == "in_progress"

    @pytest.mark.parametrize(
        "latest",
        [
            {"result": {"isError": True, "content": []}},
            {"status": "completed", "result": {"isError": False, "content": []}},
        ],
    )
    def test_recent_call_supersedes_old_fatal_error(
        self, isolated_stop_case, tmp_path, latest
    ):
        case = isolated_stop_case
        started = case.flow.flow_start(case.workflow, isolated=True)
        transcript = CodexFlowTranscript(tmp_path / "rollout.jsonl")
        transcript.append(
            started.run_id, error={"message": "earlier transport failure"}
        )
        transcript.append(started.run_id, **latest)

        assert (
            case.client.stop(started.run_id, transcript=transcript.path)["decision"]
            == "block"
        )
        assert case.flow.flow_status(started.run_id).status == "in_progress"

    @pytest.mark.parametrize(
        "other_call",
        [
            {"arguments": {"run_id": "other-run"}},
            {"server": "other-engine"},
            {"tool": "flow_status"},
        ],
    )
    def test_unrelated_tool_failure_still_blocks(
        self, isolated_stop_case, tmp_path, other_call
    ):
        case = isolated_stop_case
        started = case.flow.flow_start(case.workflow, isolated=True)
        transcript = CodexFlowTranscript(tmp_path / "rollout.jsonl")
        transcript.append(
            started.run_id, error={"message": "other call failure"}, **other_call
        )

        assert (
            case.client.stop(started.run_id, transcript=transcript.path)["decision"]
            == "block"
        )
        assert case.flow.flow_status(started.run_id).status == "in_progress"
