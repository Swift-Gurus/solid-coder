"""Reads persisted include expansions and owner closure."""

from pathlib import Path

from harness.delegation.delegation_database import DelegationDatabaseOpening
from harness.delegation.delegation_expansions_reading import DelegationExpansionsReading
from harness.delegation.delegation_owner_closure import DelegationOwnerClosure
from harness.delegation.persistence.delegation_owner_records import (
    DelegationOwnerRecordsReading,
)

"""
solid-name: DelegationOwnerStateReader
solid-category: storage
solid-spec: [SPEC-080]
solid-description: Reads the durable admission boundary of an owning run.
"""


class DelegationOwnerStateReader(DelegationExpansionsReading):
    def __init__(
        self,
        database: DelegationDatabaseOpening,
        records: DelegationOwnerRecordsReading,
    ) -> None:
        self._database = database
        self._records = records

    def expansions(self, root: Path, run_id: str) -> set[str]:
        if not self._database.exists(root):
            return set()
        with self._database.open(root) as connection:
            return self._records.expansions_in(connection, run_id)

    def closure(self, root: Path, run_id: str) -> DelegationOwnerClosure | None:
        if not self._database.exists(root):
            return None
        with self._database.open(root) as connection:
            return self._records.closure_in(connection, run_id)
