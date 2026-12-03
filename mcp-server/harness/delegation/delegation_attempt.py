"""Stores one fenced attempt at a workflow delegation."""

from dataclasses import dataclass

from harness.delegation.delegation_attempt_status import (
    IN_FLIGHT_STATUSES,
    DelegationAttemptStatus,
)
from harness.rule.rule_review_result import RuleReviewResult
from harness.workflow.workflow_result_envelope import WorkflowResultEnvelope

"""
solid-name: DelegationAttempt
solid-category: model
solid-spec: [SPEC-080]
solid-description: Identifies a delegation generation, issued start token and reserved child run.
"""


@dataclass(frozen=True)
class DelegationAttempt:
    delegation_id: str
    child_run_id: str
    generation: int
    status: DelegationAttemptStatus = DelegationAttemptStatus.QUEUED
    failure: str | None = None
    provisioned: bool = False
    admitted_at: float | None = None
    offered_at: float | None = None
    started_at: float | None = None
    result: WorkflowResultEnvelope | None = None
    review: RuleReviewResult | None = None

    @property
    def in_flight(self) -> bool:
        return self.status in IN_FLIGHT_STATUSES
