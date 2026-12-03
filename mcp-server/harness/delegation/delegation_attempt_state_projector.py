"""Classifies each attempt for its owning workflow's readiness projection."""

from typing import Protocol

from harness.delegation.delegation_attempt_disposition import (
    DelegationAttemptDisposition,
)
from harness.delegation.delegation_attempt_status import (
    IN_FLIGHT_STATUSES,
    PUBLISHED_STATUSES,
    DelegationAttemptStatus,
)
from harness.delegation.delegation_record import DelegationRecord
from harness.delegation.delegation_retry_policy import DelegationRetrying

"""
solid-name: DelegationAttemptStateProjecting
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for classifying a delegation's readiness and publication state.
"""


class DelegationAttemptStateProjecting(Protocol):
    def project(self, record: DelegationRecord) -> DelegationAttemptDisposition: ...


"""
solid-name: DelegationAttemptStateProjector
solid-category: service
solid-spec: [SPEC-080]
solid-description: Classifies published, outstanding, and exhausted attempts for workflow readiness.
"""


class DelegationAttemptStateProjector(DelegationAttemptStateProjecting):
    def __init__(self, retry: DelegationRetrying) -> None:
        self._retry = retry

    def project(self, record: DelegationRecord) -> DelegationAttemptDisposition:
        status = record.attempt.status
        failed = status == DelegationAttemptStatus.FAILED
        retryable = failed and self._retry.permits_retry(record)
        return DelegationAttemptDisposition(
            completed=status in PUBLISHED_STATUSES,
            accepted=status == DelegationAttemptStatus.ACCEPTED,
            outstanding=status in IN_FLIGHT_STATUSES or retryable,
            exhausted=failed and not retryable,
        )
