"""Verifies errors returned by an active workflow turn."""

from harness.execution.execution_outcome import ExecutionOutcome
from harness.flow.flow_stepper_fixture_factory import FlowStepperFixtureFactory

"""
solid-name: TestFlowStepperExecutionError
solid-category: unit-test
solid-spec: [SPEC-027, SPEC-031]
solid-description: Verifies that a workflow turn reports interpolation and execution errors in its response.
"""


class TestFlowStepperExecutionError:
    def test_returns_clean_error_when_execution_and_readiness_coordinator_reports_an_error(
        self,
    ):
        fixture = FlowStepperFixtureFactory().make()
        fixture.execution.coordinate.return_value = ExecutionOutcome(
            error="bad reference"
        )

        result = fixture.stepper.flow_next()

        assert result.status == "ready"
        assert result.error == "bad reference"
