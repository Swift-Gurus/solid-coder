"""Verifies terminal workflow advancement outcomes."""

from harness.flow.flow_next_result import FlowNextResult
from harness.flow.flow_stepper_fixture_factory import FlowStepperFixtureFactory
from harness.submissions.submission_outcome import SubmissionOutcome

"""
solid-name: TestFlowStepper
solid-category: unit-test
solid-spec: [SPEC-027, SPEC-031]
solid-description: Verifies that a workflow turn returns terminal submission and execution outcomes.
"""


class TestFlowStepper:
    def test_returns_terminal_result_when_submission_outcome_reports_one(self):
        fixture = FlowStepperFixtureFactory().make()
        terminal = FlowNextResult(status="failed")
        fixture.submission.submit.return_value = SubmissionOutcome(terminal=terminal)

        result = fixture.stepper.flow_next({"a-1": {"bad": "value"}})

        assert result is terminal
