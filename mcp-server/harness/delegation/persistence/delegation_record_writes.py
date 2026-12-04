"""Stores typed delegation record mutations inside an existing transaction."""

import sqlite3
from typing import Protocol

from harness.delegation.delegation_record import DelegationRecord
from pydantic import TypeAdapter

"""
solid-name: DelegationRecordWriting
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Stores initial and changed delegation records in the caller's transaction.
"""


class DelegationRecordWriting(Protocol):
    def insert(
        self, connection: sqlite3.Connection, record: DelegationRecord
    ) -> None: ...

    def update(
        self, connection: sqlite3.Connection, record: DelegationRecord
    ) -> None: ...


"""
solid-name: DelegationRecordWrites
solid-category: storage
solid-spec: [SPEC-080]
solid-description: Persists indexed delegation identity and status with its serialized payload.
"""


class DelegationRecordWrites(DelegationRecordWriting):
    def __init__(self, codec: TypeAdapter[DelegationRecord]) -> None:
        self._codec = codec

    def insert(self, connection: sqlite3.Connection, record: DelegationRecord) -> None:
        attempt = record.attempt
        assignment = record.assignment
        connection.execute(
            "INSERT INTO delegations VALUES (?, ?, ?, ?, ?, ?, ?)",
            (
                attempt.delegation_id,
                attempt.child_run_id,
                assignment.parent_run_id,
                assignment.assignment_id,
                attempt.generation,
                attempt.status,
                self._codec.dump_json(record),
            ),
        )

    def update(self, connection: sqlite3.Connection, record: DelegationRecord) -> None:
        connection.execute(
            "UPDATE delegations SET status = ?, record = ? WHERE delegation_id = ?",
            (
                record.attempt.status,
                self._codec.dump_json(record),
                record.attempt.delegation_id,
            ),
        )
