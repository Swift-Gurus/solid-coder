from harness.delegation.delegation_driver_adoption import DelegationDriverAdopting
from harness.delegation.flow_delegation_reconciler import FlowDelegationsReconciling
from harness.models import FlowDef
from harness.run.event_replaying import EventReplaying
from harness.run.event_run_location_assembling import EventRunLocationAssembling
from harness.run.run_snapshot import RunSnapshot
from harness.run.run_snapshot_resolving import RunSnapshotResolving

"""
solid-name: DelegationReconcilingSnapshotResolver
solid-category: decorator
solid-spec: [SPEC-080]
solid-description: Reconciles delegated work before the initial snapshot of an existing workflow.
"""


class DelegationReconcilingSnapshotResolver(RunSnapshotResolving):
    def __init__(
        self,
        snapshots: RunSnapshotResolving,
        replay: EventReplaying,
        reconciliation: FlowDelegationsReconciling,
        locations: EventRunLocationAssembling,
        drivers: DelegationDriverAdopting | None = None,
    ) -> None:
        self._snapshots = snapshots
        self._replay = replay
        self._reconciliation = reconciliation
        self._locations = locations
        self._drivers = drivers

    def resolve(
        self,
        events_path: str,
        flow_def: FlowDef,
        params: dict,
        *,
        step_ids: set[str] | None = None,
    ) -> RunSnapshot:
        run_id = self._replay.replay(events_path).run_id
        if run_id is not None:
            self._reconciliation.reconcile(run_id, events_path, flow_def)
            if self._drivers is not None:
                owner = self._locations.from_events(run_id, events_path)
                self._drivers.adopt(owner)
        return self._snapshots.resolve(events_path, flow_def, params, step_ids=step_ids)
