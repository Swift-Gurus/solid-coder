"""Reads persisted rule review outcomes from a run directory."""

from pathlib import Path

from harness.review.review_result import ReviewResult
from harness.rule.rule_review_result import RuleReviewResult

from testSupport.workflows.review.validation.rule_result_reading import (
    RuleResultReading,
)

"""
solid-name: RuleResultFileReader
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Reads and validates the persisted rule result and aggregate review result files written by a finished rule workflow run.
"""


class RuleResultFileReader(RuleResultReading):
    def __init__(self, project_root: Path, workflow_id: str) -> None:
        self._project_root = project_root
        self._workflow_id = workflow_id

    def rule_result(self, run_id: str) -> RuleReviewResult:
        review_directory = self._project_root / "runs" / run_id / "results" / "review"
        return RuleReviewResult.model_validate_json(
            (review_directory / self._workflow_id / run_id / "result.json").read_text()
        )

    def aggregate_result(self, run_id: str) -> ReviewResult:
        review_directory = self._project_root / "runs" / run_id / "results" / "review"
        return ReviewResult.model_validate_json(
            (review_directory / "result.json").read_text()
        )
