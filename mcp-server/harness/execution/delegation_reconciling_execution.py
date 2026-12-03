from pathlib import Path

from harness.delegation.flow_delegation_reconciler import FlowDelegationsReconciling
from harness.execution.execution_and_readiness_coordinating import (
    ExecutionAndReadinessCoordinating,
)
from harness.execution.execution_outcome import ExecutionOutcome
from harness.models import FlowDef

"""
solid-name: DelegationReconcilingExecution
solid-category: decorator
solid-spec: [SPEC-080]
solid-description: Reconciles delegation before a starting workflow reaches its first snapshot.
"""


class DelegationReconcilingExecution(ExecutionAndReadinessCoordinating):
    def __init__(
        self,
        execution: ExecutionAndReadinessCoordinating,
        reconciliation: FlowDelegationsReconciling,
    ) -> None:
        self._execution = execution
        self._reconciliation = reconciliation

    def coordinate(
        self,
        effective_base_dir: Path,
        run_id: str,
        events_path: str,
        flow_def: FlowDef,
        params: dict,
    ) -> ExecutionOutcome:
        self._reconciliation.reconcile(run_id, events_path, flow_def)
        return self._execution.coordinate(
            effective_base_dir, run_id, events_path, flow_def, params
        )
