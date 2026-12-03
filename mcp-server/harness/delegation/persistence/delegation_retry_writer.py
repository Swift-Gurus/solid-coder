"""Renews a current delegation generation after failure."""

from dataclasses import replace
from pathlib import Path

from harness.delegation.delegation_attempt_factory import DelegationAttemptCreating
from harness.delegation.delegation_attempt_status import DelegationAttemptStatus
from harness.delegation.delegation_database import DelegationDatabaseOpening
from harness.delegation.delegation_record import DelegationRecord
from harness.delegation.delegation_retry_writing import DelegationRetryWriting
from harness.delegation.persistence.delegation_open_attempts import (
    DelegationOpenAttemptReading,
)
from harness.delegation.persistence.delegation_record_writes import (
    DelegationRecordWriting,
)

"""
solid-name: DelegationRetryWriter
solid-category: storage
solid-spec: [SPEC-080]
solid-description: Issues the next generation of an open failed delegation.
"""


class DelegationRetryWriter(DelegationRetryWriting):
    def __init__(
        self,
        database: DelegationDatabaseOpening,
        current: DelegationOpenAttemptReading,
        writes: DelegationRecordWriting,
        attempts: DelegationAttemptCreating,
    ) -> None:
        self._database = database
        self._current = current
        self._writes = writes
        self._attempts = attempts

    def retry(self, root: Path, token: str) -> DelegationRecord | None:
        with self._database.open(root, write=True) as connection:
            record = self._current.current(connection, token)
            if (
                record is None
                or record.attempt.status != DelegationAttemptStatus.FAILED
            ):
                return None
            replacement = replace(
                record, attempt=self._attempts.make(record.attempt.generation + 1)
            )
            self._writes.insert(connection, replacement)
            return replacement
