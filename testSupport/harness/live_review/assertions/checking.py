"""Defines the narrow contract used by shared live assertion dispatch."""

from typing import Any, Protocol

from testSupport.harness.live_review.assertions.check import LiveReviewCheck

"""
solid-name: LiveReviewChecking
solid-category: abstraction
solid-spec: [SPEC-039]
solid-description: Contract for verifying one fixture-owned live-review check.
"""


class LiveReviewChecking(Protocol):
    def verify(self, document: dict, check: LiveReviewCheck, actual: Any) -> None: ...
