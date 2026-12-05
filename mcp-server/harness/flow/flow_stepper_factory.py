from harness.delegation.delegation_entry_preparer import DelegationEntryPreparing
from harness.delegation.parallel_delegation_waiter import ParallelDelegationWaiter
from harness.delegation.session.session_capacity_controller import (
    SessionCapacityControlling,
)
from harness.delegation.subagent.subagent_launch_failure_recorder import (
    SubagentLaunchFailureRecording,
)
from harness.execution.execution_and_readiness_coordinating import (
    ExecutionAndReadinessCoordinating,
)
from harness.flow.flow_loading import FlowLoading
from harness.flow.flow_step_entry import FlowStepEntry
from harness.flow.flow_stepper import FlowStepper
from harness.flow.flow_turn_advancement import FlowTurnAdvancement
from harness.interpolation.interpolation_guarding import InterpolationGuarding
from harness.output.output_submission_advancing import OutputSubmissionAdvancing
from harness.run.active_run_locating import ActiveRunLocating
from harness.run.run_metadata_persisting import RunMetadataPersisting
from harness.run.run_snapshot_resolving import RunSnapshotResolving
from harness.run.run_submission_assignment_annotator import (
    RunSubmissionAssignmentAnnotating,
)
from harness.storage.run_locking import RunLocking
from harness.submissions.flat_submission_recovery import FlatSubmissionRecovery

"""
solid-name: FlowStepperFactory
solid-category: factory
solid-spec: [SPEC-080]
solid-description: Provides workflow turn execution with its run-entry boundary.
"""


class FlowStepperFactory:
    def make(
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
        capacity: SessionCapacityControlling | None = None,
        native_failures: SubagentLaunchFailureRecording | None = None,
        entry: DelegationEntryPreparing | None = None,
        parallel_waiter: ParallelDelegationWaiter | None = None,
    ) -> FlowStepper:
        return FlowStepper(
            entry=FlowStepEntry(run_locks),
            locations=run_locator,
            waiter=parallel_waiter,
            turns=FlowTurnAdvancement(
                metadata_store,
                flow_loader,
                run_snapshot_resolver,
                submission_advancer,
                execution_and_readiness_coordinator,
                interpolation_guard,
                submission_assignments,
                submission_recovery,
                capacity,
                native_failures,
                entry,
            ),
        )
