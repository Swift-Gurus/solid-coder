"""Checks isolated workflow stopping through the production process."""

import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(_ROOT / "testSupport/integration-tests/hooks/stop"))

from isolated_stop_fixture import create_isolated_stop_case  # noqa: F401 — registers fixture.

"""
solid-name: TestIsolatedStopUnbound
solid-category: unit-test
solid-description: Verifies isolated workflow stop unbound.
"""


class TestIsolatedStopUnbound:
    def test_unbound_child_does_not_claim_an_isolated_run(self, isolated_stop_case):
        case = isolated_stop_case
        started = case.flow.flow_start(case.workflow, isolated=True)
        events = case.isolated_runs / started.run_id / "events.jsonl"
        before = events.read_bytes()

        assert case.client.stop(None).get("decision") != "block"
        assert events.read_bytes() == before
