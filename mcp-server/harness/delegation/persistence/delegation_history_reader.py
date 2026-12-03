"""Reads all generations in the order they were persisted."""

from pathlib import Path

from harness.delegation.delegation_database import DelegationDatabaseOpening
from harness.delegation.delegation_history_reading import DelegationHistoryReading
from harness.delegation.delegation_record import DelegationRecord
from harness.delegation.persistence.delegation_record_rows import (
    DelegationRecordRowsReading,
)

"""
solid-name: DelegationHistoryReader
solid-category: storage
solid-spec: [SPEC-080]
solid-description: Lists persisted attempt history for a single owning run.
"""


class DelegationHistoryReader(DelegationHistoryReading):
    def __init__(
        self, database: DelegationDatabaseOpening, rows: DelegationRecordRowsReading
    ) -> None:
        self._database = database
        self._rows = rows

    def history(self, root: Path, parent_id: str) -> list[DelegationRecord]:
        if not self._database.exists(root):
            return []
        with self._database.open(root) as connection:
            return self._rows.collect(
                connection,
                "SELECT record FROM delegations WHERE owner_id = ? ORDER BY rowid",
                (parent_id,),
            )
