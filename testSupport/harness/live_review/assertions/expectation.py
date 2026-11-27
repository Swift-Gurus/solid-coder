"""Defines expected findings and classifications for a live-review fixture."""

from dataclasses import dataclass, field

from testSupport.harness.live_review.assertions.check import LiveReviewCheck
from testSupport.workflows.review.expectations.live_rule_validation_expectation import (
    LiveRuleValidationExpectation,
)

FULL_HEALTH_RULES = ("code-smells", "frontmatter", "srp", "ocp", "lsp", "isp", "dry")


"""
solid-name: LiveReviewExpectation
solid-category: unit-test
solid-spec: [SPEC-039]
solid-description: Represents expected rule results, classifications and gate outcomes independently of the selected model.
"""


@dataclass(frozen=True)
class LiveReviewExpectation:
    rule: LiveRuleValidationExpectation | None = None
    exception_steps: list[str] = field(default_factory=lambda: ["classify_exception"])
    checks: list[LiveReviewCheck] = field(default_factory=list)
    partial_metrics: bool = False
    decision: str | None = None
    unit_names: list[str] = field(default_factory=list)
