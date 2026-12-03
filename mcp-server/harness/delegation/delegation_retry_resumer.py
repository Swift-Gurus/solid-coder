"""Resumes a persisted failed attempt using the shared retry budget."""

from pathlib import Path
from typing import Protocol

from harness.delegation.delegation_record import DelegationRecord
from harness.delegation.delegation_retry_policy import DelegationRetrying
from harness.delegation.delegation_retry_writing import DelegationRetryWriting

"""
solid-name: DelegationRetryResuming
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for resuming a pending retry after delegation failure.
"""


class DelegationRetryResuming(Protocol):
    def resume(self, root: Path, record: DelegationRecord) -> None: ...


"""
solid-name: DelegationRetryResumer
solid-category: service
solid-spec: [SPEC-080]
solid-description: Renews a failed delegation when another attempt remains.
"""


class DelegationRetryResumer(DelegationRetryResuming):
    def __init__(
        self, writes: DelegationRetryWriting, retry: DelegationRetrying
    ) -> None:
        self._writes = writes
        self._retry = retry

    def resume(self, root: Path, record: DelegationRecord) -> None:
        if self._retry.permits_retry(record):
            self._writes.retry(root, record.attempt.delegation_id)
