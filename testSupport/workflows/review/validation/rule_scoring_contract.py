"""Defines the scoring publication contract of executable review-rule workflows."""

from testSupport.workflows.review.validation.rule_validation_flow_case import (
    RuleValidationFlowCase,
)

"""
solid-name: RuleScoringContract
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Verifies that deterministic scoring publishes the expected metric decisions, severity, and audited result for a rule workflow.
"""


class RuleScoringContract(RuleValidationFlowCase):
    def test_mcp_scores_all_metrics_and_publishes_audited_result(self) -> None:
        checkpoint = self.harness.runner.complete()

        self.harness.scoring.assert_published(
            checkpoint,
            self.harness.results.rule_result(checkpoint.run_id),
            self.harness.results.aggregate_result(checkpoint.run_id),
        )
