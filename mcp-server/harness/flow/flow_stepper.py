"""Advances an active workflow run from submitted outputs."""

from __future__ import annotations

from harness.delegation.delegation_settlement import DelegationSettling
from harness.delegation.delegation_wait import DelegationWait
from harness.delegation.session.session_capacity_controller import (
    SessionCapacityControlling,
)
from harness.delegation.subagent.subagent_launch_failure import SubagentLaunchFailure
from harness.delegation.subagent.subagent_launch_failure_recorder import (
    SubagentLaunchFailureRecording,
)
from harness.execution.execution_and_readiness_coordinating import (
    ExecutionAndReadinessCoordinating,
)
from harness.flow.flow_loading import FlowLoading
from harness.flow.flow_next_result import FlowNextResult
from harness.flow.flow_stepping import FlowStepping
from harness.interpolation.interpolation_guarding import InterpolationGuarding
from harness.models import FlowDef
from harness.output.output_submission_advancing import OutputSubmissionAdvancing
from harness.run.active_run_locating import ActiveRunLocating
from harness.run.active_run_location import ActiveRunLocation
from harness.run.run_metadata import RunMetadata
from harness.run.run_metadata_persisting import RunMetadataPersisting
from harness.run.run_snapshot_resolving import RunSnapshotResolving
from harness.run.run_submission_assignment_annotator import (
    RunSubmissionAssignmentAnnotating,
)
from harness.storage.run_locking import RunLocking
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
        run_locks: RunLocking | None = None,
        settlement: DelegationSettling | None = None,
        capacity: SessionCapacityControlling | None = None,
        native_failures: SubagentLaunchFailureRecording | None = None,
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
        self._run_locks = run_locks
        self._settlement = settlement
        self._capacity = capacity
        self._native_failures = native_failures

    def flow_next(
        self,
        outputs: dict | None = None,
        run_id: str | None = None,
        delegation_failures: list[SubagentLaunchFailure] | None = None,
    ) -> FlowNextResult:
        location = self._run_locator.locate(run_id)
        if self._run_locks is not None:
            with self._run_locks.lock(location.run_dir / ".run.lock"):
                return self._advance(location, outputs, delegation_failures)
        return self._advance(location, outputs, delegation_failures)

    def _advance(
        self,
        location: ActiveRunLocation,
        outputs: dict | None,
        delegation_failures: list[SubagentLaunchFailure] | None,
    ) -> FlowNextResult:
        if delegation_failures and self._native_failures is not None:
            self._native_failures.record(location.run_id, delegation_failures)
        metadata = self._metadata_store.read(location.run_dir)
        flow_def = self._flow_loader.load(location.workflow_path, [])
        if self._settlement is not None:
            self._settlement.reconcile(
                location.run_id,
                location.events_path,
                any(group.delegation is not None for group in flow_def.alias_groups),
            )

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

        if (
            snapshot.run_state.delegations.closure is not None
            or snapshot.run_state.status in {"done", "failed", "timed_out", "cancelled"}
        ):
            return self._advance_ready(location, flow_def, metadata)
        if (
            location.linked
            and snapshot.ready
            and self._capacity is not None
            and not self._capacity.acquire(location.run_id)
        ):
            return FlowNextResult(
                status="waiting",
                wait=DelegationWait(snapshot.run_state.delegations.outstanding),
            )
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

        return self._advance_ready(location, flow_def, metadata)

    def _advance_ready(
        self, location: ActiveRunLocation, flow_def: FlowDef, metadata: RunMetadata
    ) -> FlowNextResult:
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
        return FlowNextResult(
            status="waiting" if execution.wait is not None else "ready",
            steps=steps,
            delegations=execution.delegations,
            wait=execution.wait,
        )
