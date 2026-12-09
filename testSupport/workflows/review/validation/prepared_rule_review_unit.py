"""Carries a review unit together with the workflow parameters prepared for it."""

from dataclasses import dataclass

from testSupport.workflows.review.validation.rule_review_unit_fixture import (
    RuleReviewUnitFixture,
)

"""
solid-name: PreparedRuleReviewUnit
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Pairs the review unit of a rule scenario with the workflow parameters prepared from its analyzed source.
"""


@dataclass(frozen=True)
class PreparedRuleReviewUnit:
    unit: RuleReviewUnitFixture
    parameters: dict
