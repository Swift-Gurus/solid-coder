"""Defines the shared live review verification boundary."""

from pathlib import Path
from typing import Protocol

from testSupport.harness.live_review.assertions.expectation import LiveReviewExpectation

"""
solid-name: LiveReviewAsserting
solid-category: abstraction
solid-spec: [SPEC-039]
solid-description: Contract for verifying saved live-review evidence.
"""


class LiveReviewAsserting(Protocol):
    def verify(
        self, directory: Path, expectation: LiveReviewExpectation, source: str
    ) -> None: ...
