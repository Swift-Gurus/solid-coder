from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[5] / "mcp-server"))

from testSupport.workflows.review.rules.structured_concurrency.structured_concurrency_flow_case import (
    StructuredConcurrencyFlowCase,
)

"""
solid-name: TestStructuredConcurrencyTaskFlow
solid-category: integration-test
solid-spec: [SPEC-039, SPEC-055, SPEC-083]
solid-description: Verifies structured concurrency task lifecycle scoping and unavailable outcomes for unverified classifications.
"""


class TestStructuredConcurrencyTaskFlow(StructuredConcurrencyFlowCase):
    __test__ = True

    def test_observation_exception_excludes_only_matching_metric(self) -> None:
        self.SCENARIO.analysis[1].output["tasks"][0]["is_test_code"] = True

        completed = self.harness.runner.complete()
        result = self.harness.results.rule_result(completed.run_id)

        self.assertEqual(
            [metric.value for metric in result.metrics], [1, 0, 1, 3, 1, 1]
        )
        self.assertEqual(result.severity, "SEVERE")
        self.assertIsNone(result.exception)

    def test_swiftui_task_does_not_exempt_its_nested_unstructured_task(self) -> None:
        tasks = self.SCENARIO.analysis[1].output["tasks"]
        tasks.insert(
            0,
            {
                **tasks[0],
                "kind": "SWIFTUI_TASK",
                "location": "View.body .task",
                "has_cancellation_path": True,
                "evidence": ".task { Task { await refreshCache() } }",
            },
        )

        completed = self.harness.runner.complete()

        self.assertEqual(
            self.harness.results.rule_result(completed.run_id).metrics[1].value, 1
        )

    def test_unverified_classification_is_unavailable_not_a_compliant_zero(
        self,
    ) -> None:
        self.SCENARIO.analysis[4].output["verification"] = {
            "status": "UNABLE_TO_VERIFY",
            "reasoning": "The wrapped SDK declaration is unavailable.",
            "evidence": "The source imports an unresolved SDK.",
        }
        self.SCENARIO.analysis[4].output["bridges"] = []

        completed = self.harness.runner.complete()
        result = self.harness.results.rule_result(completed.run_id)

        self.assertEqual(
            [metric.metric_id for metric in result.unavailable_metrics], ["SC-5"]
        )
        self.assertNotIn("SC-5", [metric.metric_id for metric in result.metrics])
        self.assertTrue(result.unavailable_metrics[0].additional_info.evidence)
