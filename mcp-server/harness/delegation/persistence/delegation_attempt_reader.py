"""Reads durable delegation identities and each owner's current attempts."""

from pathlib import Path

from harness.delegation.delegation_database import DelegationDatabaseOpening
from harness.delegation.delegation_reading import DelegationReading
from harness.delegation.delegation_record import DelegationRecord
from harness.delegation.persistence.delegation_current_records import (
    DelegationCurrentReading,
)
from harness.delegation.persistence.delegation_record_rows import (
    DelegationRecordRowsReading,
)

"""
solid-name: DelegationAttemptReader
solid-category: storage
solid-spec: [SPEC-080]
solid-description: Looks up linked attempts by token, child identity, or owning run.
"""


class DelegationAttemptReader(DelegationReading):
    def __init__(
        self,
        database: DelegationDatabaseOpening,
        rows: DelegationRecordRowsReading,
        current: DelegationCurrentReading,
    ) -> None:
        self._database = database
        self._rows = rows
        self._current = current

    def by_token(self, root: Path, delegation_id: str) -> DelegationRecord | None:
        return self._find(
            root,
            "SELECT record FROM delegations WHERE delegation_id = ?",
            delegation_id,
        )

    def by_child(self, root: Path, run_id: str) -> DelegationRecord | None:
        record = self._find(
            root, "SELECT record FROM delegations WHERE child_run_id = ?", run_id
        )
        return record if record is not None and record.attempt.provisioned else None

    def owned_by(self, root: Path, parent_id: str) -> list[DelegationRecord]:
        if not self._database.exists(root):
            return []
        with self._database.open(root) as connection:
            return self._current.owned_by(connection, parent_id)

    def _find(self, root: Path, query: str, value: str) -> DelegationRecord | None:
        if not self._database.exists(root):
            return None
        with self._database.open(root) as connection:
            return self._rows.find(connection, query, (value,))
