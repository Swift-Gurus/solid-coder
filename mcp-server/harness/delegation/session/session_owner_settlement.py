"""Settles each run that owns pending session generations."""

from pathlib import Path
from typing import Protocol

from harness.delegation.delegation_attempt_status import (
    IN_FLIGHT_STATUSES,
    DelegationAttemptStatus,
)
from harness.delegation.delegation_record import DelegationRecord
from harness.delegation.delegation_retry_policy import DelegationRetrying
from harness.delegation.delegation_run_paths import DelegationRunPathResolving
from harness.delegation.delegation_settlement import DelegationSettling
from harness.delegation.session.session_work_reading import SessionWorkReading

"""
solid-name: SessionOwnerSettling
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for reconciling owners of session work before scheduling or redelivery.
"""


class SessionOwnerSettling(Protocol):
    def reconcile_pending(self, root: Path, project: Path) -> None: ...

    def reconcile_owner(
        self, root: Path, project: Path, record: DelegationRecord
    ) -> None: ...


"""
solid-name: SessionOwnerSettlement
solid-category: service
solid-spec: [SPEC-080]
solid-description: Settles each pending session owner once and recovers retryable failed generations.
"""


class SessionOwnerSettlement(SessionOwnerSettling):
    def __init__(
        self,
        work: SessionWorkReading,
        settlement: DelegationSettling,
        paths: DelegationRunPathResolving,
        retry: DelegationRetrying,
    ) -> None:
        self._work = work
        self._settlement = settlement
        self._paths = paths
        self._retry = retry

    def reconcile_pending(self, root: Path, project: Path) -> None:
        reconciled = set()
        for record in self._work.sessions(
            root, (*IN_FLIGHT_STATUSES, DelegationAttemptStatus.FAILED)
        ):
            owner_id = record.assignment.parent_run_id
            if owner_id in reconciled:
                continue
            if (
                record.attempt.status == DelegationAttemptStatus.FAILED
                and not self._retry.permits_retry(record)
            ):
                continue
            self.reconcile_owner(root, project, record)
            reconciled.add(owner_id)

    def reconcile_owner(
        self, root: Path, project: Path, record: DelegationRecord
    ) -> None:
        owner = self._paths.owner(root, record, project)
        self._settlement.reconcile(
            record.assignment.parent_run_id, str(owner / "events.jsonl"), True
        )
