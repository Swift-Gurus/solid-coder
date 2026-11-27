"""Checks isolated workflow stopping through the production process."""

import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(_ROOT / "testSupport/integration-tests/hooks/stop"))

from isolated_stop_fixture import create_isolated_stop_case  # noqa: F401 — registers fixture.

"""
solid-name: TestIsolatedStopCompletion
solid-category: unit-test
solid-description: Verifies isolated workflow completion after denied stopping.
"""


class TestIsolatedStopCompletion:
    def test_corrected_submission_completes_the_same_run(self, isolated_stop_case):
        case = isolated_stop_case
        started = case.flow.flow_start(case.workflow, isolated=True)
        assert case.client.stop(started.run_id).get("decision") == "block"

        current = started
        while current.steps:
            current = case.flow.flow_next(
                {step.instance_id: {} for step in current.steps}, started.run_id
            )

        assert current.status == "done"
        assert case.client.stop(started.run_id).get("decision") != "block"
