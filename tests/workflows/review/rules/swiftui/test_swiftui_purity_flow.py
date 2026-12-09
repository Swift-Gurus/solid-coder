from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[5] / "mcp-server"))

from testSupport.workflows.review.rules.swiftui.swiftui_flow_case import (
    SwiftUIFlowCase,
)

"""
solid-name: TestSwiftUIPurityFlow
solid-category: integration-test
solid-spec: [SPEC-039, SPEC-055, SPEC-057, SPEC-083]
solid-description: Verifies SwiftUI view purity scoring for repeated, in-scope, and forwarded behaviors.
"""


class TestSwiftUIPurityFlow(SwiftUIFlowCase):
    __test__ = True

    def test_multiple_impure_behaviors_in_one_scope_count_once(self) -> None:
        behaviors = self.SCENARIO.analysis[2].output["behaviors"]
        behaviors.append(
            {
                **behaviors[0],
                "classification": "COMPUTE",
                "reasoning": "The same property also computes derived state.",
            }
        )

        completed = self.harness.runner.complete()

        self.assertEqual(
            self.harness.results.rule_result(completed.run_id).metrics[3].value, 2
        )

    def test_body_button_task_and_lifecycle_business_logic_are_in_scope(self) -> None:
        self.SCENARIO.analysis[2].output["behaviors"] = [
            {
                "classification": classification,
                "location": location,
                "is_preview": False,
                "reasoning": "Business logic executes directly in this view scope.",
                "evidence": evidence,
            }
            for classification, location, evidence in [
                ("TRANSFORM", "body", "Text(rows.filter { $0.active }.description)"),
                ("VALIDATE", "body.Button.action", "if query.count > 3 { save() }"),
                ("DATA_FETCH", "body.task", "await repository.fetch()"),
                ("COMPUTE", "body.onAppear", "total = price * quantity"),
            ]
        ]

        completed = self.harness.runner.complete()

        self.assertEqual(
            self.harness.results.rule_result(completed.run_id).metrics[3].value, 4
        )

    def test_forwarding_native_formatting_and_view_composition_are_pure(self) -> None:
        self.SCENARIO.analysis[2].output["behaviors"] = [
            {
                "classification": classification,
                "location": location,
                "is_preview": False,
                "reasoning": "The scope only declares UI or forwards an action.",
                "evidence": evidence,
            }
            for classification, location, evidence in [
                (
                    "ACTION_FORWARDING",
                    "body.Button.Task",
                    "Task { await viewModel.load() }",
                ),
                (
                    "NATIVE_FORMAT",
                    "body.Text",
                    'Text(price, format: .currency(code: "USD"))',
                ),
                ("VIEW_COMPOSITION", "body", "ForEach(rows) { RowView(row: $0) }"),
                ("PRESENTATION_STATE", "body.Button.action", "isExpanded.toggle()"),
                ("APPEARANCE", "badge", "Text(label).font(.headline)"),
            ]
        ]

        completed = self.harness.runner.complete()

        self.assertEqual(
            self.harness.results.rule_result(completed.run_id).metrics[3].value, 0
        )
