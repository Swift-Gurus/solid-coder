"""Builds a workflow stepper with an isolated run and controlled collaborators."""

from pathlib import Path
from unittest.mock import Mock

from harness.execution.execution_and_readiness_coordinating import (
    ExecutionAndReadinessCoordinating,
)
from harness.execution.execution_outcome import ExecutionOutcome
from harness.flow.flow_loading import FlowLoading
from harness.flow.flow_stepper_factory import FlowStepperFactory
from harness.flow.flow_stepper_fixture import FlowStepperFixture
from harness.interpolation.interpolation_error import InterpolationError
from harness.interpolation.interpolation_guard import InterpolationGuard
from harness.models import FlowDef, RunState
from harness.output.output_submission_advancing import OutputSubmissionAdvancing
from harness.run.active_run_locating import ActiveRunLocating
from harness.run.active_run_location import ActiveRunLocation
from harness.run.run_metadata import RunMetadata
from harness.run.run_metadata_persisting import RunMetadataPersisting
from harness.run.run_snapshot import RunSnapshot
from harness.run.run_snapshot_resolving import RunSnapshotResolving
from harness.run.run_submission_assignment_annotator import (
    RunSubmissionAssignmentAnnotating,
)
from harness.submissions.flat_submission_recovery import FlatSubmissionRecovery
from harness.submissions.submission_outcome import SubmissionOutcome

"""
solid-name: FlowStepperFixtureFactory
solid-category: factory
solid-spec: [SPEC-027, SPEC-031]
solid-description: Provides controlled workflow turns and records collaboration at the run, submission, and execution boundaries.
"""


class FlowStepperFixtureFactory:
    def make(
        self, *, max_turns: int = 10, snapshot_error: InterpolationError | None = None
    ) -> FlowStepperFixture:
        location = ActiveRunLocation(
            run_id="run-1",
            base_dir=Path("/runs"),
            run_dir=Path("/runs/run-1"),
            events_path="/runs/run-1/events.jsonl",
            workflow_path="/runs/run-1/workflow.yaml",
        )
        flow = FlowDef(name="test_flow", max_turns=max_turns, steps=[])
        state = RunState(completed={}, running=[], turn_count=0, status="in_progress")
        snapshot = RunSnapshot(run_state=state, flow_def=flow, ready=[])
        submissions = Mock(spec=OutputSubmissionAdvancing)
        execution = Mock(spec=ExecutionAndReadinessCoordinating)
        submissions.submit.return_value = SubmissionOutcome(run_state=state)
        execution.coordinate.return_value = ExecutionOutcome()
        assignments = Mock(spec=RunSubmissionAssignmentAnnotating)
        assignments.annotate.side_effect = lambda run_dir, steps: steps
        assignments.restore.side_effect = lambda run_dir, metadata, steps, flow_def: (
            metadata,
            steps,
        )
        stepper = FlowStepperFactory().make(
            run_locator=Mock(
                spec=ActiveRunLocating, **{"locate.return_value": location}
            ),
            metadata_store=Mock(
                spec=RunMetadataPersisting,
                **{"read.return_value": RunMetadata(params={})},
            ),
            flow_loader=Mock(spec=FlowLoading, **{"load.return_value": flow}),
            run_snapshot_resolver=Mock(
                spec=RunSnapshotResolving,
                **{
                    "resolve.return_value": snapshot,
                    "resolve.side_effect": snapshot_error,
                },
            ),
            submission_advancer=submissions,
            execution_and_readiness_coordinator=execution,
            interpolation_guard=InterpolationGuard(),
            submission_assignments=assignments,
            submission_recovery=Mock(spec=FlatSubmissionRecovery),
        )
        return FlowStepperFixture(stepper, flow, submissions, execution)
