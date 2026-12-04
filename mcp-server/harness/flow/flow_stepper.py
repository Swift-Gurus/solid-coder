"""Advances an active workflow run from submitted outputs."""

from __future__ import annotations

from harness.execution.execution_and_readiness_coordinating import (
    ExecutionAndReadinessCoordinating,
)
from harness.flow.flow_loading import FlowLoading
from harness.flow.flow_next_result import FlowNextResult
from harness.flow.flow_stepping import FlowStepping
from harness.interpolation.interpolation_guarding import InterpolationGuarding
from harness.output.output_submission_advancing import OutputSubmissionAdvancing
from harness.run.active_run_locating import ActiveRunLocating
from harness.run.run_metadata_persisting import RunMetadataPersisting
from harness.run.run_snapshot_resolving import RunSnapshotResolving
from harness.run.run_submission_assignment_annotator import (
    RunSubmissionAssignmentAnnotating,
)
from harness.submissions.flat_submission_recovery import FlatSubmissionRecovery

"""
solid-name: FlowStepper
solid-category: service
solid-spec: [SPEC-031, SPEC-037]
solid-description: Advances submitted outputs through the next executable workflow snapshot and returns its next ready result.
"""


class FlowStepper(FlowStepping):
    def __init__(
        self,
        run_locator: ActiveRunLocating,
        metadata_store: RunMetadataPersisting,
        flow_loader: FlowLoading,
        run_snapshot_resolver: RunSnapshotResolving,
        submission_advancer: OutputSubmissionAdvancing,
        execution_and_readiness_coordinator: ExecutionAndReadinessCoordinating,
        interpolation_guard: InterpolationGuarding,
        submission_assignments: RunSubmissionAssignmentAnnotating,
        submission_recovery: FlatSubmissionRecovery,
    ) -> None:
        self._run_locator = run_locator
        self._metadata_store = metadata_store
        self._flow_loader = flow_loader
        self._run_snapshot_resolver = run_snapshot_resolver
        self._submission_advancer = submission_advancer
        self._execution_and_readiness_coordinator = execution_and_readiness_coordinator
        self._interpolation_guard = interpolation_guard
        self._submission_assignments = submission_assignments
        self._submission_recovery = submission_recovery

    def flow_next(
        self, outputs: dict | None = None, run_id: str | None = None
    ) -> FlowNextResult:
        location = self._run_locator.locate(run_id)
        metadata = self._metadata_store.read(location.run_dir)
        flow_def = self._flow_loader.load(location.workflow_path, [])

        snapshot, error = self._interpolation_guard.guard(
            lambda: self._run_snapshot_resolver.resolve(
                location.events_path,
                flow_def,
                metadata.params,
                step_ids=metadata.presented_step_ids,
            )
        )
        if error is not None:
            return FlowNextResult(status="ready", error=error)
        state = snapshot.run_state
        if run_id is not None and state.status in {"done", "failed", "timed_out"}:
            return FlowNextResult(status=state.status, error=state.error)

        metadata, ready = self._submission_assignments.restore(
            location.run_dir, metadata, snapshot.ready, snapshot.flow_def
        )
        outcome = self._submission_advancer.submit(
            location.events_path,
            location.base_dir,
            location.run_id,
            ready,
            outputs or {},
            snapshot.flow_def,
        )
        if outcome.terminal is not None:
            return outcome.terminal

        presented = metadata.presented_targets
        if presented:
            retry = self._submission_recovery.retry(
                location,
                snapshot,
                ready,
                presented,
                include_instructions=not (outputs or {}).get("submissions"),
            )
            if retry is not None:
                return retry

        execution = self._execution_and_readiness_coordinator.coordinate(
            location.base_dir,
            location.run_id,
            location.events_path,
            flow_def,
            metadata.params,
        )
        if execution.error is not None:
            return FlowNextResult(status="ready", error=execution.error)
        if execution.terminal is not None:
            return execution.terminal
        steps = self._submission_assignments.annotate(location.run_dir, execution.steps)
        return FlowNextResult(status="ready", steps=steps)
