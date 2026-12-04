"""Applies writes inside the transaction that checks the active-generation fence."""

import sqlite3
from collections.abc import Callable
from pathlib import Path
from typing import Protocol

from harness.delegation.delegation_attempt_status import IN_FLIGHT_STATUSES
from harness.delegation.delegation_database import DelegationDatabaseOpening
from harness.delegation.delegation_record import DelegationRecord
from harness.delegation.persistence.delegation_open_attempts import (
    DelegationOpenAttemptReading,
)

"""
solid-name: DelegationActiveAttemptWriting
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for changing an active delegation attempt under its generation and ownership fences.
"""


class DelegationActiveAttemptWriting(Protocol):
    def apply(
        self,
        root: Path,
        token: str,
        change: Callable[[sqlite3.Connection, DelegationRecord], None],
    ) -> bool: ...


"""
solid-name: DelegationActiveAttemptWriter
solid-category: crud
solid-spec: [SPEC-080]
solid-description: Applies a change to a current, unsettled delegation in an open owner run.
"""


class DelegationActiveAttemptWriter(DelegationActiveAttemptWriting):
    def __init__(
        self,
        database: DelegationDatabaseOpening,
        current: DelegationOpenAttemptReading,
    ) -> None:
        self._database = database
        self._current = current

    def apply(
        self,
        root: Path,
        token: str,
        change: Callable[[sqlite3.Connection, DelegationRecord], None],
    ) -> bool:
        with self._database.open(root, write=True) as connection:
            record = self._current.current(connection, token)
            if record is None or record.attempt.status not in IN_FLIGHT_STATUSES:
                return False
            change(connection, record)
            return True
