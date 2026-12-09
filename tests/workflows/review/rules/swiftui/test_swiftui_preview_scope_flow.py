from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[5] / "mcp-server"))

from testSupport.workflows.review.rules.swiftui.swiftui_flow_case import (
    SwiftUIFlowCase,
)

"""
solid-name: TestSwiftUIPreviewScopeFlow
solid-category: integration-test
solid-spec: [SPEC-039, SPEC-055, SPEC-057, SPEC-083]
solid-description: Verifies SwiftUI nested preview views, unresolved preview facts, and the preview fact response schema.
"""


class TestSwiftUIPreviewScopeFlow(SwiftUIFlowCase):
    __test__ = True

    def test_preview_only_nested_view_passes_containment_and_coverage(self) -> None:
        preview = self.SCENARIO.analysis[0].output["preview_facts"][0]
        preview["is_preview"] = True
        preview["is_file_scope"] = False

        completed = self.harness.runner.complete()

        self.assertEqual(
            [
                metric.value
                for metric in self.harness.results.rule_result(
                    completed.run_id
                ).metrics[5:7]
            ],
            [0, 0],
        )

    def test_unresolved_preview_facts_are_unavailable_not_compliant(self) -> None:
        self.SCENARIO.analysis[0].output["preview_limitations"] = [
            "Preview source is incomplete."
        ]

        completed = self.harness.runner.complete()

        self.assertEqual(
            [
                metric.metric_id
                for metric in self.harness.results.rule_result(
                    completed.run_id
                ).unavailable_metrics
            ],
            ["SUI-6", "SUI-7"],
        )

    def test_preview_schema_requires_both_flags_and_exactly_one_reviewed_view(
        self,
    ) -> None:
        valid = self.SCENARIO.analysis[0].output["preview_facts"][0]
        orchestrator = self.harness.orchestrator

        for invalid in [
            [],
            [valid, valid],
            [{key: value for key, value in valid.items() if key != "is_preview"}],
            [{key: value for key, value in valid.items() if key != "has_preview"}],
            [{key: value for key, value in valid.items() if key != "evidence"}],
        ]:
            with self.subTest(preview_facts=invalid):
                started = orchestrator.flow_start(
                    "swiftui",
                    {"review_unit": {"target": {"name": "DashboardView"}}},
                    isolated=True,
                )
                classifier = next(
                    step
                    for step in started.steps
                    if step.step_id == "classify_countable_observations"
                )
                rejected = orchestrator.flow_next(
                    {
                        classifier.instance_id: {
                            **self.SCENARIO.analysis[0].output,
                            "preview_facts": invalid,
                        },
                    },
                    run_id=started.run_id,
                )
                self.assertTrue(
                    next(
                        step.rejection_reason
                        for step in rejected.steps
                        if step.step_id == "classify_countable_observations"
                    )
                )
