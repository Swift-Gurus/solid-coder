"""Checks isolated workflow stopping through the production process."""

import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(_ROOT / "testSupport/integration-tests/hooks/stop"))

from isolated_stop_fixture import create_isolated_stop_case  # noqa: F401 — registers fixture.

"""
solid-name: TestIsolatedStopIsolation
solid-category: unit-test
solid-description: Verifies isolated workflow stop isolation.
"""


class TestIsolatedStopIsolation:
    def test_only_bound_run_receives_stop_attempts(self, isolated_stop_case):
        case = isolated_stop_case
        case.flow.flow_start(case.workflow)
        first = case.flow.flow_start(case.workflow, isolated=True)
        second = case.flow.flow_start(case.workflow, isolated=True)
        other_events = case.isolated_runs / second.run_id / "events.jsonl"
        before = other_events.read_bytes()

        decision = case.client.stop(first.run_id)

        assert decision.get("decision") == "block", decision
        assert first.run_id in decision["reason"]
        assert other_events.read_bytes() == before
        assert (
            b"step_attempt_failed"
            in (case.isolated_runs / first.run_id / "events.jsonl").read_bytes()
        )
