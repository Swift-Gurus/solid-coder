"""Verifies terminal workflow advancement outcomes."""

import pytest
from harness.execution.execution_outcome import ExecutionOutcome
from harness.flow.flow_next_result import FlowNextResult
from harness.flow.flow_stepper_fixture_factory import FlowStepperFixtureFactory

"""
solid-name: TestFlowStepperExecutionTerminal
solid-category: unit-test
solid-spec: [SPEC-027, SPEC-031]
solid-description: Verifies that a workflow turn returns terminal submission and execution outcomes.
"""


class TestFlowStepperExecutionTerminal:
    @pytest.mark.parametrize(
        ("status", "max_turns"),
        [("done", 10), ("timed_out", 1), ("failed", 10)],
    )
    def test_returns_the_execution_coordinators_terminal_result(
        self, status, max_turns
    ):
        fixture = FlowStepperFixtureFactory().make(max_turns=max_turns)
        terminal = FlowNextResult(status=status)
        fixture.execution.coordinate.return_value = ExecutionOutcome(terminal=terminal)

        result = fixture.stepper.flow_next()

        assert result is terminal
        assert result.status == status
