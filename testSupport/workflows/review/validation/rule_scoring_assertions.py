"""Asserts the scored outcome published for a finished rule workflow."""

import unittest

from harness.review.review_result import ReviewResult
from harness.rule.rule_exception_outcome import RuleExceptionOutcome
from harness.rule.rule_review_result import RuleReviewResult

from testSupport.workflows.review.validation.rule_validation_scenario import (
    RuleValidationScenario,
)
from testSupport.workflows.review.validation.rule_workflow_checkpoint import (
    RuleWorkflowCheckpoint,
)

"""
solid-name: RuleScoringAssertions
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Asserts that a finished rule workflow publishes deterministic metric decisions, severity, exception outcome, and audit evidence matching its scenario.
"""


class RuleScoringAssertions:
    def __init__(
        self, case: unittest.TestCase, scenario: RuleValidationScenario
    ) -> None:
        self._case = case
        self._scenario = scenario

    def assert_published(
        self,
        checkpoint: RuleWorkflowCheckpoint,
        result: RuleReviewResult,
        aggregate: ReviewResult,
    ) -> None:
        self._case.assertEqual(checkpoint.result.status, "done")
        self._case.assertEqual(result.workflow_id, self._scenario.workflow_id)
        self._case.assertEqual(result.rule_instance_id, checkpoint.run_id)
        self._case.assertEqual(result.severity, self._scenario.final_severity)
        self._case.assertEqual(result.scoring_authority, "mcp")
        self._case.assertEqual(
            result.exception is not None, self._scenario.has_exception_step
        )
        self._case.assertFalse(
            RuleExceptionOutcome(decision=result.exception).is_excepted
        )
        self._case.assertEqual(aggregate.rule_results, [result])
        expected = self._scenario.metrics
        self._case.assertEqual(
            [metric.metric_id for metric in result.metrics],
            [metric.metric_id for metric in expected],
        )
        self._case.assertEqual(
            [metric.observation_id for metric in result.metrics],
            [metric.observation_id for metric in expected],
        )
        self._case.assertEqual(
            [metric.value for metric in result.metrics],
            [metric.value for metric in expected],
        )
        self._case.assertEqual(
            [metric.severity for metric in result.metrics],
            [metric.severity for metric in expected],
        )

    def assert_excepted_decisions_compliant(
        self, checkpoint: RuleWorkflowCheckpoint, result: RuleReviewResult
    ) -> None:
        self._case.assertEqual(checkpoint.result.status, "done")
        self._case.assertEqual(
            RuleExceptionOutcome(decision=result.exception).is_excepted,
            self._scenario.has_exception_step,
        )
        self._case.assertEqual(result.severity, "COMPLIANT")
        self._case.assertEqual(
            [metric.severity for metric in result.metrics],
            ["COMPLIANT" for _ in self._scenario.metrics],
        )
        self._case.assertTrue(
            all(metric.additional_info.evidence for metric in result.metrics)
        )

    def assert_audited(self, result: RuleReviewResult) -> None:
        coordinates = {
            (metric.metric_id, metric.observation_id)
            for metric in self._scenario.metrics
            if metric.mcp_owned
        }
        audited = [
            metric
            for metric in result.metrics
            if (metric.metric_id, metric.observation_id) in coordinates
        ]
        self._case.assertEqual(len(audited), len(coordinates))
        self._case.assertTrue(
            all(
                metric.derivation is not None
                and metric.additional_info.reasoning
                and metric.additional_info.evidence
                for metric in audited
            )
        )
