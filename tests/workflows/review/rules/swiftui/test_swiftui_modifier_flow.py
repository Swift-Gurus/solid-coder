from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[5] / "mcp-server"))

from testSupport.workflows.review.rules.swiftui.swiftui_flow_case import (
    SwiftUIFlowCase,
)

"""
solid-name: TestSwiftUIModifierFlow
solid-category: integration-test
solid-spec: [SPEC-039, SPEC-055, SPEC-057, SPEC-083]
solid-description: Verifies SwiftUI modifier chain and preview structure scoring including root exclusions and compliant thresholds.
"""


class TestSwiftUIModifierFlow(SwiftUIFlowCase):
    __test__ = True

    def test_root_modifier_chain_is_excluded_but_nested_chain_is_scored(self) -> None:
        chains = self.SCENARIO.analysis[1].output["modifier_chains"]
        chains[0]["is_nested_child"] = False
        chains[0]["modifiers"] = ["padding", "font", "background", "frame"]

        completed = self.harness.runner.complete()

        self.assertEqual(
            self.harness.results.rule_result(completed.run_id).metrics[2].value, 2
        )

    def test_preview_structure_is_excluded_without_hiding_production_members(
        self,
    ) -> None:
        self.SCENARIO.analysis[1].output["view_properties"][0]["is_preview"] = True

        completed = self.harness.runner.complete()

        self.assertEqual(
            [
                metric.value
                for metric in self.harness.results.rule_result(
                    completed.run_id
                ).metrics[:2]
            ],
            [1, 2],
        )

    def test_structure_below_all_three_thresholds_is_compliant(self) -> None:
        structure = self.SCENARIO.analysis[1].output
        structure["view_properties"][0]["deepest_path"] = ["VStack"]
        structure["view_properties"][0]["expressions"] = [
            "VStack",
            "Text",
            "Image",
            "Button",
        ]
        structure["modifier_chains"][0]["modifiers"] = ["padding"]
        structure["modifier_chains"][1]["modifiers"] = ["accessibilityIdentifier"]

        completed = self.harness.runner.complete()
        metrics = self.harness.results.rule_result(completed.run_id).metrics[:3]

        self.assertEqual([metric.value for metric in metrics], [1, 4, 1])
        self.assertEqual([metric.severity for metric in metrics], ["COMPLIANT"] * 3)
