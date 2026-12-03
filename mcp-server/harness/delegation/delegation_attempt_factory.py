"""Allocates the independent token and child identity for each generation."""

from collections.abc import Callable
from typing import Protocol

from harness.delegation.delegation_attempt import DelegationAttempt

"""
solid-name: DelegationAttemptCreating
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for allocating a new delegation attempt for a given generation.
"""


class DelegationAttemptCreating(Protocol):
    def make(self, generation: int) -> DelegationAttempt: ...


"""
solid-name: DelegationAttemptFactory
solid-category: factory
solid-spec: [SPEC-080]
solid-description: Allocates delegation tokens, child run IDs, and admission timestamps.
"""


class DelegationAttemptFactory(DelegationAttemptCreating):
    def __init__(self, new_id: Callable[[], str], clock: Callable[[], float]) -> None:
        self._new_id = new_id
        self._clock = clock

    def make(self, generation: int) -> DelegationAttempt:
        return DelegationAttempt(
            delegation_id=self._new_id(),
            child_run_id=self._new_id(),
            generation=generation,
            admitted_at=self._clock(),
        )
