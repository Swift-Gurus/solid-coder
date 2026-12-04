"""Exercises an isolated workflow's fatal MCP error through the Stop hook."""

import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(_ROOT / "testSupport/integration-tests/hooks/stop"))

from isolated_stop_fixture import create_isolated_stop_case  # noqa: F401 — registers fixture.

"""
solid-name: TestIsolatedStopServerFailure
solid-category: unit-test
solid-description: Verifies a fatal workflow server error remains visible after the isolated reviewer exits.
"""


class TestIsolatedStopServerFailure:
    def test_fatal_server_error_fails_only_the_isolated_run(self, isolated_stop_case):
        case = isolated_stop_case
        case.flow.flow_start(case.workflow)
        started = case.flow.flow_start(case.workflow, isolated=True)
        run_dir = case.isolated_runs / started.run_id
        metadata_path = run_dir / "run-metadata.json"
        metadata = metadata_path.read_bytes()
        metadata_path.unlink()
        arguments = {"run_id": started.run_id}

        failure = case.mcp.call("flow_next", arguments)["result"]

        assert failure["isError"]
        assert "run-metadata.json" in failure["content"][0]["text"]
        status = case.flow.flow_status(started.run_id)
        assert status.status == "failed"
        assert "run-metadata.json" in status.error
        assert case.client.stop(started.run_id) == {}
        assert case.flow.flow_status().status == "in_progress"

        metadata_path.write_bytes(metadata)
        events_path = run_dir / "events.jsonl"
        failed_events = events_path.read_bytes()
        repeated = case.mcp.call(
            "flow_next",
            {**arguments, "outputs": {started.steps[0].instance_id: {}}},
        )["result"]

        assert "Flow failed:" in repeated["content"][0]["text"]
        assert "run-metadata.json" in repeated["content"][0]["text"]
        assert events_path.read_bytes() == failed_events
