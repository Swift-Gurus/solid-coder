"""Defines the generation budget shared by readiness and failure recovery."""

from typing import Protocol

from harness.delegation.delegation_record import DelegationRecord

DELEGATION_MAX_ATTEMPTS = 3


"""
solid-name: DelegationRetrying
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for checking retry eligibility for a delegation generation.
"""


class DelegationRetrying(Protocol):
    def permits_retry(self, record: DelegationRecord) -> bool: ...


"""
solid-name: DelegationRetryPolicy
solid-category: service
solid-spec: [SPEC-080]
solid-description: Checks the generation budget for an individual assignment.
"""


class DelegationRetryPolicy(DelegationRetrying):
    def __init__(self, max_attempts: int) -> None:
        self._max_attempts = max_attempts

    def permits_retry(self, record: DelegationRecord) -> bool:
        return record.attempt.generation < self._max_attempts
