"""Decodes typed delegation records from transaction-local SQL rows."""

import sqlite3
from typing import Protocol

from harness.delegation.delegation_record import DelegationRecord
from pydantic import TypeAdapter

"""
solid-name: DelegationRecordRowsReading
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Decodes single and ordered delegation query results.
"""


class DelegationRecordRowsReading(Protocol):
    def find(
        self, connection: sqlite3.Connection, query: str, parameters: tuple[str, ...]
    ) -> DelegationRecord | None: ...

    def collect(
        self, connection: sqlite3.Connection, query: str, parameters: tuple[str, ...]
    ) -> list[DelegationRecord]: ...


"""
solid-name: DelegationRecordRows
solid-category: storage
solid-spec: [SPEC-080]
solid-description: Decodes SQLite record payloads consistently across journal queries.
"""


class DelegationRecordRows(DelegationRecordRowsReading):
    def __init__(self, codec: TypeAdapter[DelegationRecord]) -> None:
        self._codec = codec

    def find(
        self, connection: sqlite3.Connection, query: str, parameters: tuple[str, ...]
    ) -> DelegationRecord | None:
        row = connection.execute(query, parameters).fetchone()
        return self._codec.validate_json(row[0]) if row is not None else None

    def collect(
        self, connection: sqlite3.Connection, query: str, parameters: tuple[str, ...]
    ) -> list[DelegationRecord]:
        return [
            self._codec.validate_json(row[0])
            for row in connection.execute(query, parameters)
        ]
