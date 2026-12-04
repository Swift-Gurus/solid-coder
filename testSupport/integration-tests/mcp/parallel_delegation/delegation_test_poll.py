"""Waits for observable state with a short deadline."""

import time
from collections.abc import Callable

"""
solid-name: DelegationTestPoll
solid-category: test-support
solid-spec: [SPEC-080]
solid-description: Waits for observable delegation fixture state within a bounded interval.
"""


class DelegationTestPoll:
    def until(
        self, condition: Callable[[], bool], timeout: float, failure: str
    ) -> None:
        deadline = time.monotonic() + timeout
        while not condition():
            if time.monotonic() >= deadline:
                raise AssertionError(failure)
            time.sleep(0.03)
