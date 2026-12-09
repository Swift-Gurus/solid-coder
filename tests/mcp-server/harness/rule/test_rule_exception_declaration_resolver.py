import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "mcp-server"))

from harness.rule.rule_declaration import RuleDeclaration
from harness.rule.rule_exception_decision import RuleExceptionDecision
from harness.rule.rule_exception_declaration_resolver import (
    RuleExceptionDeclarationResolver,
)

from testSupport.harness.rule.rule_step_list_builder import RuleStepListBuilder

"""
solid-name: TestRuleExceptionDeclarationResolver
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Verifies a rule's exception source is derived from its own exception-typed step or fixed decision, ignores non-exception steps, and is absent when neither is declared.
"""


class TestRuleExceptionDeclarationResolver(unittest.TestCase):
    def setUp(self) -> None:
        self.sut = RuleExceptionDeclarationResolver()

    def test_exception_step_wins_as_the_step_source(self) -> None:
        steps = RuleStepListBuilder().with_exception_step("classify").build()

        declaration = self.sut.resolve(RuleDeclaration(), steps)

        self.assertEqual((declaration.kind, declaration.step_id), ("step", "classify"))

    def test_fixed_decision_is_the_fixed_source(self) -> None:
        decision = RuleExceptionDecision.model_validate(
            {
                "is_exception": False,
                "additional_info": {"reasoning": "Why.", "evidence": "Where."},
            }
        )

        declaration = self.sut.resolve(RuleDeclaration(exception=decision), [])

        self.assertEqual(declaration.kind, "fixed")
        self.assertEqual(declaration.fixed_decision, decision)

    def test_missing_sources_resolve_to_none(self) -> None:
        declaration = self.sut.resolve(RuleDeclaration(), [])

        self.assertEqual(declaration.kind, "none")

    def test_only_non_exception_steps_without_fixed_decision_resolve_to_none(
        self,
    ) -> None:
        steps = RuleStepListBuilder().with_metric_step("measure").build()

        declaration = self.sut.resolve(RuleDeclaration(), steps)

        self.assertEqual(declaration.kind, "none")

    def test_mixed_steps_resolve_to_the_exception_step_source(self) -> None:
        steps = (
            RuleStepListBuilder()
            .with_metric_step("measure")
            .with_exception_step("classify")
            .build()
        )

        declaration = self.sut.resolve(RuleDeclaration(), steps)

        self.assertEqual((declaration.kind, declaration.step_id), ("step", "classify"))
