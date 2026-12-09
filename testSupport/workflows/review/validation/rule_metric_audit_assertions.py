"""Asserts that rule metric measurements are audited before scoring."""

import unittest

from harness.run.flow_run_orchestrating import FlowRunOrchestrating

from testSupport.workflows.review.validation.rule_result_reading import (
    RuleResultReading,
)
from testSupport.workflows.review.validation.rule_scoring_assertions import (
    RuleScoringAssertions,
)
from testSupport.workflows.review.validation.rule_validation_scenario import (
    RuleValidationScenario,
)
from testSupport.workflows.review.validation.rule_workflow_running import (
    RuleWorkflowRunning,
)

"""
solid-name: RuleMetricAuditAssertions
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Asserts that a model-owned metric reply without audit information is rejected and that deterministic metrics carry their derivation and evidence once scored.
"""


class RuleMetricAuditAssertions:
    def __init__(
        self,
        case: unittest.TestCase,
        scenario: RuleValidationScenario,
        runner: RuleWorkflowRunning,
        orchestrator: FlowRunOrchestrating,
        results: RuleResultReading,
        scoring: RuleScoringAssertions,
    ) -> None:
        self._case = case
        self._scenario = scenario
        self._runner = runner
        self._orchestrator = orchestrator
        self._results = results
        self._scoring = scoring

    def assert_audited_before_scoring(self) -> None:
        model_metric = next(
            (metric for metric in self._scenario.metrics if not metric.mcp_owned),
            None,
        )
        has_mcp_metrics = any(metric.mcp_owned for metric in self._scenario.metrics)

        if model_metric is None:
            if not has_mcp_metrics:
                return
            run_id = self._runner.complete().run_id
        else:
            checkpoint = self._runner.analyze()
            metric_step = next(
                step
                for step in checkpoint.result.steps
                if step.step_id == model_metric.step_id
            )
            rejected = self._orchestrator.flow_next(
                {metric_step.instance_id: {"value": model_metric.value}}
            )
            self._case.assertEqual(rejected.status, "ready")
            rejected_metric = next(
                step for step in rejected.steps if step.step_id == model_metric.step_id
            )
            self._case.assertIn("additional_info", rejected_metric.rejection_reason)
            if not has_mcp_metrics:
                return
            run_id = checkpoint.run_id
            self._runner.finish(rejected, run_id)

        self._scoring.assert_audited(self._results.rule_result(run_id))
