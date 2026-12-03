"""Finds current delegation attempts whose owning run remains open."""

import sqlite3
from typing import Protocol

from harness.delegation.delegation_record import DelegationRecord
from harness.delegation.persistence.delegation_current_records import (
    DelegationCurrentReading,
)
from harness.delegation.persistence.delegation_owner_records import (
    DelegationOwnerRecordsReading,
)

"""
solid-name: DelegationOpenAttemptReading
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for reading current delegation attempts whose owners remain open.
"""


class DelegationOpenAttemptReading(Protocol):
    def current(
        self, connection: sqlite3.Connection, token: str
    ) -> DelegationRecord | None: ...


"""
solid-name: DelegationOpenAttempts
solid-category: service
solid-spec: [SPEC-080]
solid-description: Enforces the common ownership and generation fence for transaction-local mutations.
"""


class DelegationOpenAttempts(DelegationOpenAttemptReading):
    def __init__(
        self, attempts: DelegationCurrentReading, owners: DelegationOwnerRecordsReading
    ) -> None:
        self._attempts = attempts
        self._owners = owners

    def current(
        self, connection: sqlite3.Connection, token: str
    ) -> DelegationRecord | None:
        record = self._attempts.by_token(connection, token)
        if (
            record is None
            or self._owners.closure_in(connection, record.assignment.parent_run_id)
            is not None
        ):
            return None
        return record
