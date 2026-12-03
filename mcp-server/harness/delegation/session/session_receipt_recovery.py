"""Reconciles a finished transport with its authoritative child outcome."""

from pathlib import Path
from typing import Protocol

from harness.delegation.delegation_attempt_status import (
    IN_FLIGHT_STATUSES,
    DelegationAttemptStatus,
)
from harness.delegation.delegation_failure_handler import DelegationFailureHandling
from harness.delegation.delegation_reading import DelegationReading
from harness.delegation.delegation_record import DelegationRecord
from harness.delegation.session.session_lease_reading import SessionLeaseReading
from harness.delegation.session.session_owner_settlement import SessionOwnerSettling

_MAX_TRANSPORT_DELIVERIES = 3


"""
solid-name: SessionReceiptRecovering
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for checking if finished session deliveries can be repeated after reconciliation.
"""


class SessionReceiptRecovering(Protocol):
    def ready(
        self, root: Path, project: Path, record: DelegationRecord
    ) -> DelegationRecord | None: ...


"""
solid-name: SessionReceiptRecovery
solid-category: service
solid-spec: [SPEC-080]
solid-description: Refreshes a generation after settlement before redelivering or exhausting transport.
"""


class SessionReceiptRecovery(SessionReceiptRecovering):
    def __init__(
        self,
        leases: SessionLeaseReading,
        records: DelegationReading,
        owners: SessionOwnerSettling,
        failures: DelegationFailureHandling,
    ) -> None:
        self._leases = leases
        self._records = records
        self._owners = owners
        self._failures = failures

    def ready(
        self, root: Path, project: Path, record: DelegationRecord
    ) -> DelegationRecord | None:
        token = record.attempt.delegation_id
        latest = self._leases.latest(root, token)
        if latest is None or latest.phase != "finished":
            return record
        self._owners.reconcile_owner(root, project, record)
        current = next(
            (
                entry
                for entry in self._records.owned_by(
                    root, record.assignment.parent_run_id
                )
                if entry.attempt.delegation_id == token
                and entry.attempt.status in IN_FLIGHT_STATUSES
            ),
            None,
        )
        if current is None or latest.delivery < _MAX_TRANSPORT_DELIVERIES:
            return current
        if current.attempt.status == DelegationAttemptStatus.QUEUED:
            reason = (
                latest.receipt
                or "Worker transport returned before the child workflow reached a terminal state"
            )
            self._failures.fail(root, current, reason)
        return None
