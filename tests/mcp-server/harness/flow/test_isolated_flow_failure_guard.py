"""Verifies which isolated submission errors are recorded as terminal failures."""

import pytest
from harness.flow.flow_wait_cancelled import FlowWaitCancelled
from harness.flow.isolated_flow_failure_guard_fixture import (
    IsolatedFlowFailureGuardFixture,
)

"""
solid-name: TestIsolatedFlowFailureGuard
solid-category: unit-test
solid-spec: [SPEC-081]
solid-description: Verifies a cancelled wait propagates without failing the run while ordinary errors append run_failed.
"""


class TestIsolatedFlowFailureGuard:
    def test_cancelled_wait_propagates_without_recording_run_failed(self):
        fixture = IsolatedFlowFailureGuardFixture(FlowWaitCancelled())

        with pytest.raises(FlowWaitCancelled):
            fixture.guard.flow_next(run_id=fixture.RUN_ID)

        fixture.appender.append.assert_not_called()

    def test_ordinary_error_records_run_failed_for_in_progress_run(self):
        fixture = IsolatedFlowFailureGuardFixture(RuntimeError("boom"))

        with pytest.raises(RuntimeError, match="boom"):
            fixture.guard.flow_next(run_id=fixture.RUN_ID)

        fixture.appender.append.assert_called_once()
        assert fixture.appender.append.call_args.args[1] == "run_failed"
        assert fixture.appender.append.call_args.args[2]["reason"] == (
            "Flow failed: boom"
        )
