from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[5] / "mcp-server"))

from testSupport.workflows.review.rules.swiftui.swiftui_flow_case import (
    SwiftUIFlowCase,
)

"""
solid-name: TestSwiftUIUnavailableFlow
solid-category: unit-test
solid-spec: [SPEC-039, SPEC-055, SPEC-057, SPEC-083]
solid-description: Verifies that incomplete SwiftUI structure and purity classifications are unavailable rather than zero and that purity evidence is required.
"""


class TestSwiftUIUnavailableFlow(SwiftUIFlowCase):
    __test__ = True

    def test_incomplete_structure_is_unavailable_not_zero(self) -> None:
        self.SCENARIO.analysis[1].output["limitations"] = [
            "Custom builder declaration is unavailable."
        ]

        completed = self.harness.runner.complete()
        result = self.harness.results.rule_result(completed.run_id)

        self.assertEqual(
            [metric.metric_id for metric in result.unavailable_metrics],
            ["SUI-1", "SUI-2", "SUI-3"],
        )
        self.assertNotIn("SUI-1", [metric.metric_id for metric in result.metrics])

    def test_incomplete_purity_is_unavailable_not_zero(self) -> None:
        self.SCENARIO.analysis[2].output["limitations"] = [
            "A helper implementation is missing."
        ]

        completed = self.harness.runner.complete()

        self.assertEqual(
            [
                metric.metric_id
                for metric in self.harness.results.rule_result(
                    completed.run_id
                ).unavailable_metrics
            ],
            ["SUI-4"],
        )

    def test_purity_rejects_missing_evidence_before_scoring(self) -> None:
        started = self.harness.starter.start()
        output = self.SCENARIO.analysis[2].output
        del output["behaviors"][0]["evidence"]
        classifier = next(
            step for step in started.steps if step.step_id == "classify_view_purity"
        )

        rejected = self.harness.orchestrator.flow_next({classifier.instance_id: output})

        self.assertIn(
            "evidence",
            next(
                step.rejection_reason
                for step in rejected.steps
                if step.step_id == "classify_view_purity"
            ),
        )
