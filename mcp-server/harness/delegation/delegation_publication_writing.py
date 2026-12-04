"""Defines the fenced write of a terminal child workflow outcome."""

from pathlib import Path
from typing import Protocol

from harness.rule.rule_review_result import RuleReviewResult
from harness.workflow.workflow_result_envelope import WorkflowResultEnvelope

"""
solid-name: DelegationPublicationWriting
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for settling the exact issued child attempt and publishing its validated result.
"""


class DelegationPublicationWriting(Protocol):
    def accept(
        self,
        root: Path,
        token: str,
        child_run_id: str,
        result: WorkflowResultEnvelope | None,
        review: RuleReviewResult | None = None,
    ) -> bool: ...
