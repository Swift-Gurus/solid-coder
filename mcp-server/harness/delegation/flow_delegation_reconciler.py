from harness.delegation.delegation_settlement import DelegationSettling
from harness.delegation.flow_delegations_reconciling import FlowDelegationsReconciling
from harness.models import FlowDef

"""
solid-name: FlowDelegationReconciler
solid-category: service
solid-spec: [SPEC-080]
solid-description: Settles delegated work for an active workflow using its include definition.
"""


class FlowDelegationReconciler(FlowDelegationsReconciling):
    def __init__(self, settlement: DelegationSettling) -> None:
        self._settlement = settlement

    def reconcile(self, run_id: str, events_path: str, flow_def: FlowDef) -> None:
        self._settlement.reconcile(
            run_id,
            events_path,
            any(group.delegation is not None for group in flow_def.alias_groups),
        )
