"""Settles each current delegation attempt from its durable child outcome."""

from pathlib import Path
from typing import Protocol

from harness.delegation.delegated_child_result_reader import DelegatedChildResultReading
from harness.delegation.delegation_attempt_policy import DelegationAttemptResolving
from harness.delegation.delegation_attempt_status import (
    IN_FLIGHT_STATUSES,
    DelegationAttemptStatus,
)
from harness.delegation.delegation_failure_handler import DelegationFailureHandling
from harness.delegation.delegation_publication_writing import (
    DelegationPublicationWriting,
)
from harness.delegation.delegation_record import DelegationRecord
from harness.delegation.delegation_retry_resumer import DelegationRetryResuming
from harness.delegation.delegation_run_paths import DelegationRunPathResolving

"""
solid-name: DelegationAttemptSettling
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for settling one unresolved delegation against its child workflow outcome.
"""


class DelegationAttemptSettling(Protocol):
    def settle(self, root: Path, project: Path, record: DelegationRecord) -> None: ...


"""
solid-name: DelegationAttemptSettlement
solid-category: service
solid-spec: [SPEC-080]
solid-description: Publishes authoritative child outcomes or advances attempt expiry and retry.
"""


class DelegationAttemptSettlement(DelegationAttemptSettling):
    def __init__(
        self,
        failures: DelegationFailureHandling,
        retries: DelegationRetryResuming,
        publication: DelegationPublicationWriting,
        paths: DelegationRunPathResolving,
        results: DelegatedChildResultReading,
        attempts: DelegationAttemptResolving,
    ) -> None:
        self._failures = failures
        self._retries = retries
        self._publication = publication
        self._paths = paths
        self._results = results
        self._attempts = attempts

    def settle(self, root: Path, project: Path, record: DelegationRecord) -> None:
        attempt = record.attempt
        token = attempt.delegation_id
        if attempt.status == DelegationAttemptStatus.FAILED:
            self._retries.resume(root, record)
            return
        if attempt.status not in IN_FLIGHT_STATUSES:
            return
        failure = None
        if attempt.status == DelegationAttemptStatus.STARTED:
            result = self._results.read(
                record, self._paths.child(root, record, project)
            )
            if result.terminal and result.failure is None:
                self._publication.accept(
                    root, token, attempt.child_run_id, result.result, result.review
                )
                return
            failure = result.failure
        failure = failure or self._attempts.expiry_reason(record)
        if failure is not None:
            self._failures.fail(root, record, failure)
