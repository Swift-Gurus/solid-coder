"""Provides deterministic elapsed time for workflow lease tests."""

from time import time

"""
solid-name: DelegationTestClock
solid-category: test-support
solid-spec: [SPEC-080]
solid-description: Allows delegation tests to advance past a lease or deadline without waiting.
"""


class DelegationTestClock:
    def __init__(self) -> None:
        self._timestamp = time()

    def __call__(self) -> float:
        return self._timestamp

    def advance(self, seconds: float) -> None:
        self._timestamp += seconds
