from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[5] / "mcp-server"))

from testSupport.workflows.review.rules.swiftui.swiftui_flow_case import (
    SwiftUIFlowCase,
)

"""
solid-name: TestSwiftUIPreviewFlow
solid-category: integration-test
solid-spec: [SPEC-039, SPEC-055, SPEC-057, SPEC-083]
solid-description: Verifies SwiftUI preview handling for purity and for preview-only file scope views.
"""


class TestSwiftUIPreviewFlow(SwiftUIFlowCase):
    __test__ = True

    def test_preview_impurity_does_not_hide_production_impurity(self) -> None:
        self.SCENARIO.analysis[2].output["behaviors"][0]["is_preview"] = True

        completed = self.harness.runner.complete()

        self.assertEqual(
            self.harness.results.rule_result(completed.run_id).metrics[3].value, 1
        )

    def test_production_view_with_preview_remains_subject_to_purity(self) -> None:
        self.SCENARIO.analysis[0].output["preview_facts"][0]["has_preview"] = True

        completed = self.harness.runner.complete()
        metrics = self.harness.results.rule_result(completed.run_id).metrics

        self.assertEqual([metric.value for metric in metrics[5:7]], [0, 0])
        self.assertEqual(metrics[3].severity, "SEVERE")

    def test_preview_only_file_scope_view_fails_containment_not_coverage(self) -> None:
        self.SCENARIO.analysis[0].output["preview_facts"][0]["is_preview"] = True

        completed = self.harness.runner.complete()

        self.assertEqual(
            [
                metric.value
                for metric in self.harness.results.rule_result(
                    completed.run_id
                ).metrics[5:7]
            ],
            [1, 0],
        )
