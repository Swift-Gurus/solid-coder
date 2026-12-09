"""Defines reading of persisted rule review outcomes."""

from typing import Protocol

from harness.review.review_result import ReviewResult
from harness.rule.rule_review_result import RuleReviewResult

"""
solid-name: RuleResultReading
solid-category: abstraction
solid-spec: [SPEC-083]
solid-description: Contract for reading the persisted rule result and aggregate review result of a finished run.
"""


class RuleResultReading(Protocol):
    def rule_result(self, run_id: str) -> RuleReviewResult: ...

    def aggregate_result(self, run_id: str) -> ReviewResult: ...
