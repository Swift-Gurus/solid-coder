"""Decides when a worker loses its lease."""

from collections.abc import Callable
from typing import Protocol

from harness.delegation.delegation_attempt_status import DelegationAttemptStatus
from harness.delegation.delegation_record import DelegationRecord
from harness.delegation.worker_mode import WorkerMode

"""
solid-name: DelegationAttemptResolving
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for expiry decisions for an individual delegation attempt.
"""


class DelegationAttemptResolving(Protocol):
    def expiry_reason(self, record: DelegationRecord) -> str | None: ...


"""
solid-name: DelegationAttemptPolicy
solid-category: service
solid-spec: [SPEC-080]
solid-description: Applies separate claim and execution deadlines to a delegation generation.
"""


class DelegationAttemptPolicy(DelegationAttemptResolving):
    def __init__(
        self,
        clock: Callable[[], float],
        lease_seconds: float,
    ) -> None:
        self._clock = clock
        self._lease_seconds = lease_seconds

    def expiry_reason(self, record: DelegationRecord) -> str | None:
        attempt = record.attempt
        now = self._clock()
        if (
            attempt.status == DelegationAttemptStatus.STARTED
            and attempt.started_at is not None
            and now >= attempt.started_at + self._lease_seconds
        ):
            return "Child workflow exceeded its execution lease"
        if (
            attempt.status == DelegationAttemptStatus.QUEUED
            and record.assignment.invocation.worker_mode is WorkerMode.SUBAGENT
            and attempt.offered_at is not None
            and now >= attempt.offered_at + self._lease_seconds
        ):
            return "Issued subagent did not claim its workflow before lease expiry"
        return None
