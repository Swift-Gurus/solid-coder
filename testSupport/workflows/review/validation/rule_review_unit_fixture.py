"""Identifies the review unit a rule validation scenario reviews."""

from dataclasses import dataclass

"""
solid-name: RuleReviewUnitFixture
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Carries the name and source text of the review unit a rule validation scenario reviews.
"""


@dataclass(frozen=True)
class RuleReviewUnitFixture:
    name: str
    source: str
