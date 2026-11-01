"""Dispatches fixture-owned checks to their responsibility-specific assertions."""

from collections.abc import Callable, Mapping
from typing import Any

from testSupport.harness.live_review.assertions.check import LiveReviewCheck
from testSupport.harness.live_review.assertions.checking import LiveReviewChecking

"""
solid-name: LiveReviewCheckAssertions
solid-category: unit-test
solid-spec: [SPEC-039]
solid-description: Coordinates shared value, record and evidence checks for live reviews.
"""


class LiveReviewCheckAssertions:
    def __init__(
        self,
        select: Callable[[dict, LiveReviewCheck], Any],
        assertions: Mapping[str, LiveReviewChecking],
    ) -> None:
        self._select = select
        self._assertions = assertions

    def verify(self, document, check) -> None:
        self._assertions[check.op].verify(
            document, check, self._select(document, check)
        )
