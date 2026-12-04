"""Verifies the resolved workflow context and frontier for a continuing run."""

from harness.execution.execution_outcome import ExecutionOutcome
from harness.flow.flow_stepper_fixture_factory import FlowStepperFixtureFactory
from harness.step.step_result import StepResult

"""
solid-name: TestFlowStepperReadiness
solid-category: unit-test
solid-spec: [SPEC-027, SPEC-031]
solid-description: Verifies that active run context reaches execution and yields the next ready workflow steps.
"""


class TestFlowStepperReadiness:
    def test_returns_next_ready_steps_when_run_continues(self):
        fixture = FlowStepperFixtureFactory().make()
        step = StepResult(
            step_id="step-b",
            instance_id="step-b-1",
            prompt="Do step-b",
            execution={"mode": "inline"},
        )
        fixture.execution.coordinate.return_value = ExecutionOutcome(steps=[step])

        result = fixture.stepper.flow_next({"step-a-1": {}})

        assert result.status == "ready"
        assert result.steps == [step]
