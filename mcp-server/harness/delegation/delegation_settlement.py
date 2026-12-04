"""Coordinates owner and attempt reconciliation."""

from typing import Protocol

from harness.delegation.delegation_attempt_settlement import DelegationAttemptSettling
from harness.delegation.delegation_owner_reconciler import DelegationOwnerReconciling
from harness.project_context import ProjectDirectoryReading
from harness.run.runs_base_dir_resolving import RunsBaseDirResolving

"""
solid-name: DelegationSettling
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for reconciling linked workflows within the owning workflow's deadline.
"""


class DelegationSettling(Protocol):
    def reconcile(self, run_id: str, events_path: str, may_delegate: bool) -> None: ...


"""
solid-name: DelegationSettlement
solid-category: service
solid-spec: [SPEC-080]
solid-description: Coordinates reconciliation of an owning workflow and its linked attempts.
"""


class DelegationSettlement(DelegationSettling):
    def __init__(
        self,
        root: RunsBaseDirResolving,
        project: ProjectDirectoryReading,
        owners: DelegationOwnerReconciling,
        attempts: DelegationAttemptSettling,
    ) -> None:
        self._root = root
        self._project = project
        self._owners = owners
        self._attempts = attempts

    def reconcile(self, run_id: str, events_path: str, may_delegate: bool) -> None:
        root = self._root.resolve()
        records = self._owners.pending(root, run_id, events_path, may_delegate)
        if records is None:
            return
        project = self._project.read()
        for record in records:
            self._attempts.settle(root, project, record)
