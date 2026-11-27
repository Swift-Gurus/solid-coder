"""Checks isolated workflow stopping through the production process."""

import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(_ROOT / "testSupport/integration-tests/hooks/stop"))

from isolated_stop_fixture import create_isolated_stop_case  # noqa: F401 — registers fixture.

"""
solid-name: TestIsolatedStopExhaustion
solid-category: unit-test
solid-description: Verifies isolated workflow stop retry exhaustion.
"""


class TestIsolatedStopExhaustion:
    def test_repeated_stops_exhaust_existing_attempt_budget(self, isolated_stop_case):
        case = isolated_stop_case
        started = case.flow.flow_start(case.workflow, isolated=True)
        decisions = [
            case.client.stop(started.run_id, repeated=index > 0) for index in range(4)
        ]

        assert [item.get("decision") == "block" for item in decisions] == [
            True,
            True,
            True,
            False,
        ]
        assert case.flow.flow_status(started.run_id).status == "failed"
