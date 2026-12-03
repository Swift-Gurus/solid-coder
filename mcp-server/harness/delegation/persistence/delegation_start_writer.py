"""Persists provisioning for the current delegation generation."""

import sqlite3
from collections.abc import Callable
from dataclasses import replace
from pathlib import Path
from typing import Protocol

from harness.delegation.delegation_attempt_status import DelegationAttemptStatus
from harness.delegation.delegation_record import DelegationRecord
from harness.delegation.persistence.delegation_active_attempt_writer import (
    DelegationActiveAttemptWriting,
)
from harness.delegation.persistence.delegation_record_writes import (
    DelegationRecordWriting,
)

"""
solid-name: DelegationStartWriting
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for marking a current delegation attempt as provisioned.
"""


class DelegationStartWriting(Protocol):
    def started(self, root: Path, token: str) -> bool: ...


"""
solid-name: DelegationStartWriter
solid-category: crud
solid-spec: [SPEC-080]
solid-description: Records provisioning and preserves the first start timestamp of a current attempt.
"""


class DelegationStartWriter(DelegationStartWriting):
    def __init__(
        self,
        active: DelegationActiveAttemptWriting,
        writes: DelegationRecordWriting,
        clock: Callable[[], float],
    ) -> None:
        self._active = active
        self._writes = writes
        self._clock = clock

    def started(self, root: Path, token: str) -> bool:
        return self._active.apply(root, token, self._start)

    def _start(self, connection: sqlite3.Connection, record: DelegationRecord) -> None:
        attempt = record.attempt
        started_at = (
            attempt.started_at if attempt.started_at is not None else self._clock()
        )
        provisioned = replace(
            attempt,
            status=DelegationAttemptStatus.STARTED,
            failure=None,
            provisioned=True,
            started_at=started_at,
        )
        self._writes.update(connection, replace(record, attempt=provisioned))
