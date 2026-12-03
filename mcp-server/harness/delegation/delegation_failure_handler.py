"""Records a new delegation failure and hands off renewal."""

from pathlib import Path

from harness.delegation.delegation_failure_handling import DelegationFailureHandling
from harness.delegation.delegation_record import DelegationRecord
from harness.delegation.delegation_retry_resumer import DelegationRetryResuming
from harness.delegation.persistence.delegation_failure_writer import (
    DelegationFailureWriting,
)

"""
solid-name: DelegationFailureHandler
solid-category: service
solid-spec: [SPEC-080]
solid-description: Records a new delegation failure and advances its retry.
"""


class DelegationFailureHandler(DelegationFailureHandling):
    def __init__(
        self,
        failures: DelegationFailureWriting,
        retries: DelegationRetryResuming,
    ) -> None:
        self._failures = failures
        self._retries = retries

    def fail(self, root: Path, record: DelegationRecord, reason: str) -> None:
        if self._failures.failed(root, record.attempt.delegation_id, reason):
            self._retries.resume(root, record)
