"""Cancels an owner's unsettled descendants inside the caller's transaction."""

import sqlite3
from dataclasses import replace
from typing import Protocol

from harness.delegation.delegation_attempt_status import (
    IN_FLIGHT_STATUSES,
    DelegationAttemptStatus,
)
from harness.delegation.delegation_owner_closure import DelegationOwnerClosure
from harness.delegation.persistence.delegation_current_records import (
    DelegationCurrentReading,
)
from harness.delegation.persistence.delegation_record_writes import (
    DelegationRecordWriting,
)

"""
solid-name: DelegationTreeClosing
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for closing a delegation subtree within the caller's transaction.
"""


class DelegationTreeClosing(Protocol):
    def close_in(
        self,
        connection: sqlite3.Connection,
        owner_id: str,
        outcome: DelegationOwnerClosure,
    ) -> None: ...


"""
solid-name: DelegationTreeWriter
solid-category: storage
solid-spec: [SPEC-080]
solid-description: Fences an owner and cancels unsettled generations along its descendant tree.
"""


class DelegationTreeWriter(DelegationTreeClosing):
    def __init__(
        self, current: DelegationCurrentReading, writes: DelegationRecordWriting
    ) -> None:
        self._current = current
        self._writes = writes

    def close_in(
        self,
        connection: sqlite3.Connection,
        owner_id: str,
        outcome: DelegationOwnerClosure,
    ) -> None:
        has_drivers = (
            connection.execute(
                "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'delegation_drivers'"
            ).fetchone()
            is not None
        )
        pending = [owner_id]
        while pending:
            current = pending.pop()
            result = connection.execute(
                "INSERT OR IGNORE INTO delegation_closures VALUES (?, ?, ?)",
                (current, outcome.status, outcome.reason),
            )
            if has_drivers:
                connection.execute(
                    "DELETE FROM delegation_drivers WHERE owner_id = ?", (current,)
                )
            if result.rowcount != 1:
                continue
            for record in self._current.owned_by(connection, current):
                if record.attempt.status in (
                    *IN_FLIGHT_STATUSES,
                    DelegationAttemptStatus.FAILED,
                ):
                    self._writes.update(
                        connection,
                        replace(
                            record,
                            attempt=replace(
                                record.attempt,
                                status=DelegationAttemptStatus.CANCELLED,
                                failure=outcome.reason,
                            ),
                        ),
                    )
                    pending.append(record.attempt.child_run_id)
