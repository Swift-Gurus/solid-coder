"""Represents an observed state of a linked child run."""

from dataclasses import dataclass

from harness.rule.rule_review_result import RuleReviewResult
from harness.workflow.workflow_result_envelope import WorkflowResultEnvelope

"""
solid-name: DelegatedChildResult
solid-category: model
solid-spec: [SPEC-080]
solid-description: Carries an authoritative terminal child outcome and optional validated output envelope.
"""


@dataclass(frozen=True)
class DelegatedChildResult:
    terminal: bool = False
    result: WorkflowResultEnvelope | None = None
    failure: str | None = None
    review: RuleReviewResult | None = None
