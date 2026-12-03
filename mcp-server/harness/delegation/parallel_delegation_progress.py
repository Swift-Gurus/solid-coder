"""Reads changes that can move a held delegation frontier."""

from harness.delegation.delegation_expansions_reading import DelegationExpansionsReading
from harness.delegation.delegation_reading import DelegationReading
from harness.delegation.delegation_settlement import DelegationSettling
from harness.delegation.session.session_lease_reading import SessionLeaseReading
from harness.run.active_run_location import ActiveRunLocation
from harness.run.runs_base_dir_resolving import RunsBaseDirResolving

"""
solid-name: ParallelDelegationProgress
solid-category: service
solid-spec: [SPEC-081]
solid-description: Observes committed child lifecycle and productive session capacity for a waiting parent run.
"""


class ParallelDelegationProgress:
    def __init__(
        self,
        root: RunsBaseDirResolving,
        records: DelegationReading,
        owners: DelegationExpansionsReading,
        leases: SessionLeaseReading,
        settlement: DelegationSettling,
    ) -> None:
        self._root = root
        self._records = records
        self._owners = owners
        self._leases = leases
        self._settlement = settlement

    def read(self, owner: ActiveRunLocation) -> tuple:
        self._settlement.reconcile(owner.run_id, owner.events_path, may_delegate=True)
        root = self._root.resolve()
        closure = self._owners.closure(root, owner.run_id)
        attempts = tuple(
            (record.attempt.delegation_id, record.attempt.status)
            for record in self._records.owned_by(root, owner.run_id)
        )
        occupied = (
            sum(
                lease.phase in {"reserved", "running"}
                for lease in self._leases.active(root)
            )
            if owner.linked
            else 0
        )
        return closure, attempts, occupied
