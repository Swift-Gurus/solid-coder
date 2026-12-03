from typing import Protocol

from harness.delegation.delegation_driver_adoption import DelegationDriverAdopting
from harness.delegation.flow_delegation_reconciler import FlowDelegationsReconciling
from harness.models import FlowDef
from harness.run.active_run_location import ActiveRunLocation

"""
solid-name: DelegationEntryPreparing
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for preparing delegated work before a workflow entry snapshot.
"""


class DelegationEntryPreparing(Protocol):
    def prepare(self, location: ActiveRunLocation, flow_def: FlowDef) -> None: ...


"""
solid-name: DelegationEntryPreparer
solid-category: service
solid-spec: [SPEC-080]
solid-description: Reconciles delegated work for a located workflow before resolving its entry snapshot.
"""


class DelegationEntryPreparer(DelegationEntryPreparing):
    def __init__(
        self,
        reconciliation: FlowDelegationsReconciling,
        drivers: DelegationDriverAdopting | None = None,
    ) -> None:
        self._reconciliation = reconciliation
        self._drivers = drivers

    def prepare(self, location: ActiveRunLocation, flow_def: FlowDef) -> None:
        self._reconciliation.reconcile(location.run_id, location.events_path, flow_def)
        if self._drivers is not None:
            self._drivers.adopt(location)
