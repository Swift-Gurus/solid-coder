"""Validates deterministic rule matcher compilation into workflow conditions."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str((Path(__file__).resolve().parents[4]) / "mcp-server"))

from findings.review_unit_kind import ReviewUnitKind
from harness.condition.all_condition import AllCondition
from harness.condition.comparison_condition import ComparisonCondition
from harness.condition.condition_conjoiner import ConditionConjoiner
from harness.condition.condition_operator import ConditionOperator
from harness.flow.flow_validation_error import FlowValidationError
from harness.rule.rule_match_condition_compiler import RuleMatchConditionCompiler
from harness.rule.rule_match_declaration import RuleMatchDeclaration
from harness.rule.rule_selection import RuleSelection
from harness.rule.rule_selection_condition_compiler import (
    RuleSelectionConditionCompiler,
)
from harness.workflow.workflow_expression import WorkflowExpression
from harness.workflow.workflow_input_binding import WorkflowInputBinding


class TestRuleMatchConditionCompiler(unittest.TestCase):
    def setUp(self) -> None:
        self.sut = RuleMatchConditionCompiler(
            RuleSelectionConditionCompiler(),
            ConditionConjoiner(),
        )
        self.bindings = [
            WorkflowInputBinding(
                "review_unit", WorkflowExpression("params.review_unit")
            )
        ]

    def test_empty_matcher_needs_no_runtime_condition(self) -> None:
        self.assertIsNone(self.sut.compile(RuleMatchDeclaration(), []))

    def test_compiles_every_match_dimension_with_exact_semantics(self) -> None:
        result = self.sut.compile(
            RuleMatchDeclaration(
                file_extensions=RuleSelection(
                    included=[".swift", ".py"],
                    excluded=[".md"],
                ),
                unit_kinds=RuleSelection(
                    included=[ReviewUnitKind.CLASS, ReviewUnitKind.STRUCT],
                    excluded=[ReviewUnitKind.FUNCTION],
                ),
                tags=RuleSelection(
                    included=["ui", "swiftui"],
                    excluded=["test", "generated"],
                ),
            ),
            self.bindings,
        )

        self.assertEqual(
            result,
            AllCondition(
                conditions=(
                    self._comparison(
                        "params.review_unit.applicability.file_extension",
                        ConditionOperator.IN,
                        [".swift", ".py"],
                    ),
                    self._comparison(
                        "params.review_unit.applicability.file_extension",
                        ConditionOperator.NOT_IN,
                        [".md"],
                    ),
                    self._comparison(
                        "params.review_unit.applicability.unit_kind",
                        ConditionOperator.IN,
                        ["class", "struct"],
                    ),
                    self._comparison(
                        "params.review_unit.applicability.unit_kind",
                        ConditionOperator.NOT_IN,
                        ["function"],
                    ),
                    self._comparison(
                        "params.review_unit.applicability.tags",
                        ConditionOperator.CONTAINS,
                        "ui",
                    ),
                    self._comparison(
                        "params.review_unit.applicability.tags",
                        ConditionOperator.CONTAINS,
                        "swiftui",
                    ),
                    self._comparison(
                        "params.review_unit.applicability.tags",
                        ConditionOperator.NOT_CONTAINS,
                        "test",
                    ),
                    self._comparison(
                        "params.review_unit.applicability.tags",
                        ConditionOperator.NOT_CONTAINS,
                        "generated",
                    ),
                )
            ),
        )

    def test_compiles_match_against_the_explicit_parent_binding(self) -> None:
        match = RuleMatchDeclaration(tags=RuleSelection(included=["swiftui"]))
        for reference in ["item", "steps.prepare.outputs.review_file"]:
            with self.subTest(reference=reference):
                condition = self.sut.compile(
                    match,
                    [
                        WorkflowInputBinding(
                            "review_unit",
                            WorkflowExpression(reference),
                        )
                    ],
                )
                self.assertEqual(
                    condition.reference.value, f"{reference}.applicability.tags"
                )

    def test_match_requires_an_explicit_review_unit_binding(self) -> None:
        with self.assertRaisesRegex(FlowValidationError, "review_unit"):
            self.sut.compile(
                RuleMatchDeclaration(tags=RuleSelection(included=["swiftui"])), []
            )

    def _comparison(
        self,
        reference: str,
        operator: ConditionOperator,
        expected: object,
    ) -> ComparisonCondition:
        return ComparisonCondition(
            reference=WorkflowExpression(reference),
            operator=operator,
            expected=expected,
        )


if __name__ == "__main__":
    unittest.main()
