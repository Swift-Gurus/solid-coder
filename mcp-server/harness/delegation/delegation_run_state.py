"""Summarizes current journal state for one workflow owner."""

from dataclasses import dataclass, field

from harness.delegation.delegation_owner_closure import DelegationOwnerClosure
from harness.delegation.delegation_record import DelegationRecord
from harness.rule.rule_review_result import RuleReviewResult
from harness.workflow.workflow_result_envelope import WorkflowResultEnvelope

"""
solid-name: DelegationRunState
solid-category: model
solid-spec: [SPEC-080]
solid-description: Carries settled include boundaries, ordered results, active ownership, and terminal delegation failures.
"""


@dataclass(frozen=True)
class DelegationRunState:
    expanded: set[str] = field(default_factory=set)
    completed: set[str] = field(default_factory=set)
    results: dict[str, list[WorkflowResultEnvelope]] = field(default_factory=dict)
    reviews: list[RuleReviewResult] = field(default_factory=list)
    outstanding: int = 0
    failure: DelegationRecord | None = None
    closure: DelegationOwnerClosure | None = None
