from __future__ import annotations

from harness.delegation.delegation_entry_preparer import DelegationEntryPreparing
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
from harness.flow.flow_turn_advancing import FlowTurnAdvancing
from harness.interpolation.interpolation_guarding import InterpolationGuarding
from harness.models import FlowDef
from harness.output.output_submission_advancing import OutputSubmissionAdvancing
from harness.run.active_run_location import ActiveRunLocation
from harness.run.run_metadata import RunMetadata
from harness.run.run_metadata_persisting import RunMetadataPersisting
from harness.run.run_snapshot import RunSnapshot
from harness.run.run_snapshot_resolving import RunSnapshotResolving
from harness.run.run_submission_assignment_annotator import (
    RunSubmissionAssignmentAnnotating,
)
from harness.submissions.flat_submission_recovery import FlatSubmissionRecovery

"""
solid-name: FlowTurnAdvancement
solid-category: service
solid-spec: [SPEC-080]
solid-description: Advances submitted workflow outputs and returns the next ready or terminal result.
"""


class FlowTurnAdvancement(FlowTurnAdvancing):
    def __init__(
        self,
        metadata_store: RunMetadataPersisting,
        flow_loader: FlowLoading,
        run_snapshot_resolver: RunSnapshotResolving,
        submission_advancer: OutputSubmissionAdvancing,
        execution_and_readiness_coordinator: ExecutionAndReadinessCoordinating,
        interpolation_guard: InterpolationGuarding,
        submission_assignments: RunSubmissionAssignmentAnnotating,
        submission_recovery: FlatSubmissionRecovery,
        capacity: SessionCapacityControlling | None = None,
        native_failures: SubagentLaunchFailureRecording | None = None,
        entry: DelegationEntryPreparing | None = None,
    ) -> None:
        self._metadata_store = metadata_store
        self._flow_loader = flow_loader
        self._run_snapshot_resolver = run_snapshot_resolver
        self._submission_advancer = submission_advancer
        self._execution_and_readiness_coordinator = execution_and_readiness_coordinator
        self._interpolation_guard = interpolation_guard
        self._submission_assignments = submission_assignments
        self._submission_recovery = submission_recovery
        self._capacity = capacity
        self._native_failures = native_failures
        self._entry = entry

    def advance(
        self,
        location: ActiveRunLocation,
        outputs: dict | None,
        delegation_failures: list[SubagentLaunchFailure] | None,
    ) -> FlowNextResult:
        if delegation_failures and self._native_failures is not None:
            self._native_failures.record(location.run_id, delegation_failures)
        metadata = self._metadata_store.read(location.run_dir)
        flow_def = self._flow_loader.load(location.workflow_path, [])

        snapshot, error = self._interpolation_guard.guard(
            lambda: self._first_snapshot(location, flow_def, metadata)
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
                wait=DelegationWait(
                    snapshot.run_state.delegations.outstanding,
                    parallel=any(
                        group.parallel_boundary
                        for group in snapshot.flow_def.alias_groups
                    ),
                ),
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

    def _first_snapshot(
        self, location: ActiveRunLocation, flow_def: FlowDef, metadata: RunMetadata
    ) -> RunSnapshot:
        if self._entry is not None:
            self._entry.prepare(location, flow_def)
        return self._run_snapshot_resolver.resolve(
            location.events_path,
            flow_def,
            metadata.params,
            step_ids=metadata.presented_step_ids,
        )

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
