"""Verifies native offers from parallel review workflows."""

from collections.abc import Callable

"""
solid-name: ParallelDelegationOffers
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Verifies native workflow starts name the expected flow and carry distinct assignment identifiers.
"""


class ParallelDelegationOffers:
    def __init__(self, check_start: Callable[[dict], None]) -> None:
        self._check_start = check_start

    def assert_start_calls(self, calls, *, flow="acceptance-review-rule"):
        assert len({call["arguments"]["delegation_id"] for call in calls}) == len(calls)
        for call in calls:
            self._check_start(call)
            assert call["arguments"]["flow"] == flow
