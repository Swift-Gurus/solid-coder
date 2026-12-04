"""Queries the durable owner boundary inside an existing transaction."""

import sqlite3

from harness.delegation.delegation_owner_closure import DelegationOwnerClosure
from harness.delegation.persistence.delegation_owner_records_reading import (
    DelegationOwnerRecordsReading,
)

"""
solid-name: DelegationOwnerRecords
solid-category: storage
solid-spec: [SPEC-080]
solid-description: Reads persisted expansion and closure records for a workflow owner.
"""


class DelegationOwnerRecords(DelegationOwnerRecordsReading):
    def expansions_in(self, connection: sqlite3.Connection, run_id: str) -> set[str]:
        rows = connection.execute(
            "SELECT include_coordinate FROM delegation_expansions WHERE owner_id = ?",
            (run_id,),
        )
        return {row[0] for row in rows}

    def closure_in(
        self, connection: sqlite3.Connection, run_id: str
    ) -> DelegationOwnerClosure | None:
        row = connection.execute(
            "SELECT status, reason FROM delegation_closures WHERE owner_id = ?",
            (run_id,),
        ).fetchone()
        return DelegationOwnerClosure(*row) if row is not None else None
