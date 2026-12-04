"""Reserves and rejects native worker offers within the owner's transaction."""

from collections.abc import Callable
from dataclasses import replace
from pathlib import Path

from harness.delegation.delegation_attempt_status import (
    IN_FLIGHT_STATUSES,
    DelegationAttemptStatus,
)
from harness.delegation.delegation_database import DelegationDatabaseOpening
from harness.delegation.delegation_record import DelegationRecord
from harness.delegation.persistence.delegation_current_records import (
    DelegationCurrentReading,
)
from harness.delegation.persistence.delegation_open_attempts import (
    DelegationOpenAttemptReading,
)
from harness.delegation.persistence.delegation_owner_records import (
    DelegationOwnerRecordsReading,
)
from harness.delegation.persistence.delegation_record_writes import (
    DelegationRecordWriting,
)
from harness.delegation.subagent.subagent_offer_storing import SubagentOfferStoring
from harness.delegation.worker_mode import WorkerMode

"""
solid-name: SubagentOfferStore
solid-category: storage
solid-spec: [SPEC-080]
solid-description: Enforces native claim capacity and guards rejection for active offers.
"""


class SubagentOfferStore(SubagentOfferStoring):
    def __init__(
        self,
        database: DelegationDatabaseOpening,
        current: DelegationCurrentReading,
        open_attempts: DelegationOpenAttemptReading,
        owners: DelegationOwnerRecordsReading,
        writes: DelegationRecordWriting,
        clock: Callable[[], float],
    ) -> None:
        self._database = database
        self._current = current
        self._open_attempts = open_attempts
        self._owners = owners
        self._writes = writes
        self._clock = clock

    def offer(
        self, root: Path, owner_id: str, limit: int | None
    ) -> list[DelegationRecord]:
        with self._database.open(root, write=True) as connection:
            if self._owners.closure_in(connection, owner_id) is not None:
                return []
            eligible = [
                record
                for record in self._current.owned_by(connection, owner_id)
                if record.assignment.invocation.worker_mode is WorkerMode.SUBAGENT
                and record.attempt.status in IN_FLIGHT_STATUSES
            ]
            capacity = len(eligible) if limit is None else limit
            active = sum(
                record.attempt.status == DelegationAttemptStatus.STARTED
                for record in eligible
            )
            reserved = [
                record
                for record in eligible
                if record.attempt.status == DelegationAttemptStatus.QUEUED
                and record.attempt.offered_at is not None
            ]
            new = [
                record
                for record in eligible
                if record.attempt.status == DelegationAttemptStatus.QUEUED
                and record.attempt.offered_at is None
            ]
            slots = max(0, capacity - active)
            offered = reserved[:slots]
            for record in new[: max(0, slots - len(reserved))]:
                prepared = replace(
                    record, attempt=replace(record.attempt, offered_at=self._clock())
                )
                self._writes.update(connection, prepared)
                offered.append(prepared)
            return offered

    def reject_offer(
        self,
        root: Path,
        owner_id: str,
        token: str,
        reason: str,
        *,
        require_offer: bool = True,
    ) -> bool:
        with self._database.open(root, write=True) as connection:
            record = self._open_attempts.current(connection, token)
            if (
                record is None
                or record.assignment.parent_run_id != owner_id
                or record.assignment.invocation.worker_mode is not WorkerMode.SUBAGENT
                or record.attempt.status != DelegationAttemptStatus.QUEUED
                or require_offer
                and record.attempt.offered_at is None
            ):
                return False
            self._writes.update(
                connection,
                replace(
                    record,
                    attempt=replace(
                        record.attempt,
                        status=DelegationAttemptStatus.FAILED,
                        failure=reason,
                    ),
                ),
            )
            return True
