"""Decides when a worker loses its lease or may be retried."""

from collections.abc import Callable
from typing import Protocol

from harness.delegation.delegation_record import DelegationRecord
from harness.delegation.worker_mode import WorkerMode

DELEGATION_MAX_ATTEMPTS = 3

"""
solid-name: DelegationAttemptResolving
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for expiry and retry decisions for an individual delegation attempt.
"""


class DelegationAttemptResolving(Protocol):
    def expiry_reason(self, record: DelegationRecord) -> str | None: ...

    def permits_retry(self, record: DelegationRecord) -> bool: ...


"""
solid-name: DelegationAttemptPolicy
solid-category: service
solid-spec: [SPEC-080]
solid-description: Applies separate claim and execution leases while keeping retries local to one invocation.
"""


class DelegationAttemptPolicy(DelegationAttemptResolving):
    def __init__(
        self,
        clock: Callable[[], float],
        lease_seconds: float,
        max_attempts: int,
    ) -> None:
        self._clock = clock
        self._lease_seconds = lease_seconds
        self._max_attempts = max_attempts

    def expiry_reason(self, record: DelegationRecord) -> str | None:
        attempt = record.attempt
        now = self._clock()
        if (
            attempt.status == "started"
            and attempt.started_at is not None
            and now >= attempt.started_at + self._lease_seconds
        ):
            return "Child workflow exceeded its execution lease"
        if (
            attempt.status == "queued"
            and record.assignment.invocation.worker_mode is WorkerMode.SUBAGENT
            and attempt.offered_at is not None
            and now >= attempt.offered_at + self._lease_seconds
        ):
            return "Issued subagent did not claim its workflow before lease expiry"
        return None

    def permits_retry(self, record: DelegationRecord) -> bool:
        return record.attempt.generation < self._max_attempts
