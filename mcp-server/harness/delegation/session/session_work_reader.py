"""Reads current session attempts for dispatch and owner reconciliation."""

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
from harness.delegation.session.session_work_reading import SessionWorkReading
from harness.delegation.worker_mode import WorkerMode

"""
solid-name: SessionWorkReader
solid-category: storage
solid-spec: [SPEC-080]
solid-description: Lists current session generations that can be dispatched or reconciled.
"""


class SessionWorkReader(SessionWorkReading):
    def __init__(
        self, database: DelegationDatabaseOpening, current: DelegationCurrentReading
    ) -> None:
        self._database = database
        self._current = current

    def sessions(
        self,
        root: Path,
        statuses: tuple[DelegationAttemptStatus, ...] = IN_FLIGHT_STATUSES,
    ) -> list[DelegationRecord]:
        if not self._database.exists(root):
            return []
        with self._database.open(root) as connection:
            records = self._current.with_statuses(connection, statuses)
        return [
            record
            for record in records
            if record.assignment.invocation.worker_mode is WorkerMode.SESSION
        ]
