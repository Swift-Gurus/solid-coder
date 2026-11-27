"""Checks isolated workflow stopping through the production process."""

import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(_ROOT / "testSupport/integration-tests/hooks/stop"))

from isolated_stop_fixture import create_isolated_stop_case  # noqa: F401 — registers fixture.

"""
solid-name: TestIsolatedStopBinding
solid-category: unit-test
solid-description: Verifies isolated workflow stop binding.
"""


class TestIsolatedStopBinding:
    def test_pending_run_blocks_without_a_session_pointer(self, isolated_stop_case):
        case = isolated_stop_case
        started = case.flow.flow_start(case.workflow, isolated=True)

        decision = case.client.stop(started.run_id)

        assert decision.get("decision") == "block", decision
        assert started.run_id in decision["reason"]
        assert "flow_next" in decision["reason"]
        assert "submit_batch_findings" not in decision["reason"]
