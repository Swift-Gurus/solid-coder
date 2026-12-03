"""Verifies that a submitted output reaches the correct active run."""

from pathlib import Path
from unittest.mock import call

from harness.flow.flow_stepper_fixture_factory import FlowStepperFixtureFactory
from harness.submissions.submission_outcome import SubmissionOutcome

"""
solid-name: TestFlowStepperSubmission
solid-category: unit-test
solid-spec: [SPEC-027, SPEC-031]
solid-description: Verifies that submitted outputs use the resolved workflow and active run snapshot.
"""


class TestFlowStepperSubmission:
    def test_submits_the_resolved_ready_snapshot_and_outputs(self):
        fixture = FlowStepperFixtureFactory().make()
        fixture.submission.submit.return_value = SubmissionOutcome()

        fixture.stepper.flow_next({"step-a-1": {"result": "ok"}})

        assert fixture.submission.submit.call_args_list == [
            call(
                "/runs/run-1/events.jsonl",
                Path("/runs"),
                "run-1",
                [],
                {"step-a-1": {"result": "ok"}},
                fixture.flow,
            )
        ]
