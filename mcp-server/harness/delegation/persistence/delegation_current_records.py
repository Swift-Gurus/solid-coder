"""Queries the latest generation of each assignment inside a transaction."""

import sqlite3
from typing import Protocol

from harness.delegation.delegation_attempt_status import DelegationAttemptStatus
from harness.delegation.delegation_record import DelegationRecord
from harness.delegation.persistence.delegation_record_rows import (
    DelegationRecordRowsReading,
)

_CURRENT_RECORDS = """
    SELECT active.record FROM delegations AS active
    WHERE NOT EXISTS (
        SELECT 1 FROM delegations AS newer
        WHERE newer.assignment_id = active.assignment_id
          AND newer.generation > active.generation
    )
"""


"""
solid-name: DelegationCurrentReading
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for looking up current delegation attempts by token, owner, or status.
"""


class DelegationCurrentReading(Protocol):
    def by_token(
        self, connection: sqlite3.Connection, token: str
    ) -> DelegationRecord | None: ...

    def owned_by(
        self, connection: sqlite3.Connection, parent_id: str
    ) -> list[DelegationRecord]: ...

    def with_statuses(
        self,
        connection: sqlite3.Connection,
        statuses: tuple[DelegationAttemptStatus, ...],
    ) -> list[DelegationRecord]: ...


"""
solid-name: DelegationCurrentRecords
solid-category: crud
solid-spec: [SPEC-080]
solid-description: Selects current delegation generations in first-admission order.
"""


class DelegationCurrentRecords(DelegationCurrentReading):
    def __init__(self, rows: DelegationRecordRowsReading) -> None:
        self._rows = rows

    def by_token(
        self, connection: sqlite3.Connection, token: str
    ) -> DelegationRecord | None:
        return self._rows.find(
            connection,
            f"{_CURRENT_RECORDS} AND active.delegation_id = ?",
            (token,),
        )

    def owned_by(
        self, connection: sqlite3.Connection, parent_id: str
    ) -> list[DelegationRecord]:
        return self._rows.collect(
            connection,
            f"""
            {_CURRENT_RECORDS}
            AND active.owner_id = ?
            ORDER BY (SELECT first.rowid FROM delegations AS first
                      WHERE first.assignment_id = active.assignment_id AND first.generation = 1)
            """,
            (parent_id,),
        )

    def with_statuses(
        self,
        connection: sqlite3.Connection,
        statuses: tuple[DelegationAttemptStatus, ...],
    ) -> list[DelegationRecord]:
        placeholders = ", ".join("?" for _ in statuses)
        return self._rows.collect(
            connection,
            f"{_CURRENT_RECORDS} AND active.status IN ({placeholders}) ORDER BY active.rowid",
            statuses,
        )
