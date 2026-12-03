"""Records a failed delegation and closes any provisioned child subtree atomically."""

import sqlite3
from dataclasses import replace
from functools import partial
from pathlib import Path
from typing import Protocol

from harness.delegation.delegation_attempt_status import DelegationAttemptStatus
from harness.delegation.delegation_owner_closure import DelegationOwnerClosure
from harness.delegation.delegation_record import DelegationRecord
from harness.delegation.persistence.delegation_active_attempt_writer import (
    DelegationActiveAttemptWriting,
)
from harness.delegation.persistence.delegation_record_writes import (
    DelegationRecordWriting,
)
from harness.delegation.persistence.delegation_tree_writer import DelegationTreeClosing

"""
solid-name: DelegationFailureWriting
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for failing the current attempt and cancelling its child subtree.
"""


class DelegationFailureWriting(Protocol):
    def failed(self, root: Path, token: str, reason: str) -> bool: ...


"""
solid-name: DelegationFailureWriter
solid-category: crud
solid-spec: [SPEC-080]
solid-description: Records a current generation's failure and closes the child workflow's unsettled descendants.
"""


class DelegationFailureWriter(DelegationFailureWriting):
    def __init__(
        self,
        active: DelegationActiveAttemptWriting,
        writes: DelegationRecordWriting,
        tree: DelegationTreeClosing,
    ) -> None:
        self._active = active
        self._writes = writes
        self._tree = tree

    def failed(self, root: Path, token: str, reason: str) -> bool:
        return self._active.apply(root, token, partial(self._fail, reason=reason))

    def _fail(
        self, connection: sqlite3.Connection, record: DelegationRecord, *, reason: str
    ) -> None:
        attempt = record.attempt
        failure = replace(
            attempt, status=DelegationAttemptStatus.FAILED, failure=reason
        )
        self._writes.update(connection, replace(record, attempt=failure))
        if attempt.provisioned:
            self._tree.close_in(
                connection,
                attempt.child_run_id,
                DelegationOwnerClosure(
                    "cancelled", reason or "Owning delegation failed"
                ),
            )
