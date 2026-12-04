"""Reads current workflow-run status."""

from __future__ import annotations

from harness.condition.condition_serializing import ConditionSerializing
from harness.delegation.delegation_entry_preparer import DelegationEntryPreparing
from harness.flow.flow_loading import FlowLoading
from harness.flow.flow_status_reading import FlowStatusReading
from harness.flow.flow_status_result import FlowStatusResult
from harness.interpolation.interpolation_error import InterpolationError
from harness.run.active_run_locating import ActiveRunLocating
from harness.run.active_run_location import ActiveRunLocation
from harness.run.event_replaying import EventReplaying
from harness.run.run_metadata_persisting import RunMetadataPersisting
from harness.run.run_snapshot_resolving import RunSnapshotResolving
from harness.step.step_skip_status import StepSkipStatus
from harness.workflow.workflow_condition_status import WorkflowConditionStatus

"""
solid-name: FlowStatusReader
solid-category: service
solid-spec: [SPEC-031, SPEC-037]
solid-description: Reads execution, skip, and workflow eligibility state for a flow run.
"""


class FlowStatusReader(FlowStatusReading):
    def __init__(
        self,
        run_locator: ActiveRunLocating,
        metadata_store: RunMetadataPersisting,
        flow_loader: FlowLoading,
        run_snapshot_resolver: RunSnapshotResolving,
        condition_serializer: ConditionSerializing,
        event_replayer: EventReplaying,
        entry: DelegationEntryPreparing | None = None,
    ) -> None:
        self._run_locator = run_locator
        self._metadata_store = metadata_store
        self._flow_loader = flow_loader
        self._run_snapshot_resolver = run_snapshot_resolver
        self._condition_serializer = condition_serializer
        self._event_replayer = event_replayer
        self._entry = entry

    def flow_status(self, run_id: str | None = None) -> FlowStatusResult:
        try:
            location = self._run_locator.locate(run_id)
        except (FileNotFoundError, KeyError):
            return FlowStatusResult(
                flow="",
                run_id="",
                status="no_active_run",
                turn_count=0,
                max_turns=0,
                completed=[],
                running=[],
                pending=[],
            )

        try:
            return self._read_status(location)
        except Exception as error:
            if run_id is not None and not location.linked:
                try:
                    state = self._event_replayer.replay(location.events_path)
                except Exception as replay_error:
                    raise error from replay_error
                if state.status == "failed" and state.terminal_reason is not None:
                    return FlowStatusResult(
                        flow="",
                        run_id=location.run_id,
                        status=state.status,
                        turn_count=state.turn_count,
                        max_turns=0,
                        completed=list(state.completed),
                        running=list(state.running),
                        pending=[],
                        error=state.terminal_reason,
                    )
            raise

    def _read_status(self, location: ActiveRunLocation) -> FlowStatusResult:
        flow_def = self._flow_loader.load(location.workflow_path, [])
        metadata = self._metadata_store.read(location.run_dir)

        try:
            if self._entry is not None:
                self._entry.prepare(location, flow_def)
            snapshot = self._run_snapshot_resolver.resolve(
                location.events_path,
                flow_def,
                metadata.params,
                step_ids=metadata.presented_step_ids,
            )
        except InterpolationError as exc:
            return FlowStatusResult(
                flow=flow_def.name,
                run_id=location.run_id,
                status="error",
                turn_count=0,
                max_turns=flow_def.max_turns,
                completed=[],
                running=[],
                pending=[],
                error=str(exc),
            )

        workflow_decision = snapshot.run_state.workflow_condition_decision
        workflow_condition = (
            WorkflowConditionStatus(
                matched=workflow_decision.matched,
                condition=self._condition_serializer.serialize(
                    workflow_decision.condition
                ),
            )
            if workflow_decision is not None
            else None
        )

        presented = metadata.presented_targets
        pending_instance_ids = (
            {target.instance_id for target in presented}
            if presented is not None
            else None
        )
        return FlowStatusResult(
            flow=flow_def.name,
            run_id=location.run_id,
            status=(
                snapshot.run_state.delegations.closure.status
                if snapshot.run_state.delegations.closure is not None
                else snapshot.run_state.status
            ),
            turn_count=snapshot.run_state.turn_count,
            max_turns=flow_def.max_turns,
            completed=list(snapshot.run_state.completed.keys()),
            running=list(snapshot.run_state.running),
            pending=[
                instance.step_id
                for instance in snapshot.ready
                if pending_instance_ids is None
                or instance.instance_id in pending_instance_ids
            ],
            skipped=[
                StepSkipStatus(
                    step_id=skip.step_id,
                    instance_id=skip.instance_id,
                    condition=self._condition_serializer.serialize(skip.condition),
                    item=skip.item,
                    iteration_index=skip.iteration_index,
                )
                for skip in snapshot.run_state.skipped_instances.values()
            ],
            workflow_condition=workflow_condition,
            error=(
                snapshot.run_state.delegations.closure.reason
                if snapshot.run_state.delegations.closure is not None
                else snapshot.run_state.terminal_reason
            ),
        )
