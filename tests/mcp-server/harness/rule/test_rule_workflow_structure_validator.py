import sys
import unittest
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(_PROJECT_ROOT / "mcp-server"))

from harness.flow.flow_validation_error import FlowValidationError
from harness.flow.flow_validation_error_factory import FlowValidationErrorFactory
from harness.rule.rule_exception_decision import RuleExceptionDecision
from harness.rule.rule_workflow_structure_validator import (
    RuleWorkflowStructureValidator,
)

from testSupport.harness.rule.rule_workflow_scope_builder import (
    RuleWorkflowScopeBuilder,
)

"""
solid-name: TestRuleWorkflowStructureValidator
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Verifies that rule workflows may omit an exception source while multiple exception steps and combined fixed and step exceptions are rejected.
"""


class TestRuleWorkflowStructureValidator(unittest.TestCase):
    def setUp(self) -> None:
        self.sut = RuleWorkflowStructureValidator(FlowValidationErrorFactory())

    def test_accepts_a_rule_without_any_exception_source(self) -> None:
        declarations = self.sut.validate(RuleWorkflowScopeBuilder().build())

        self.assertEqual([item.metric_id for item in declarations], ["TEST-1"])

    def test_accepts_a_rule_with_one_exception_step(self) -> None:
        scope = RuleWorkflowScopeBuilder().with_exception_steps(1).build()

        self.assertEqual(len(self.sut.validate(scope)), 1)

    def test_rejects_a_rule_with_more_than_one_exception_step(self) -> None:
        scope = RuleWorkflowScopeBuilder().with_exception_steps(2).build()

        with self.assertRaisesRegex(FlowValidationError, "at most one 'exception'"):
            self.sut.validate(scope)

    def test_rejects_a_fixed_exception_combined_with_an_exception_step(self) -> None:
        decision = RuleExceptionDecision.model_validate(
            {
                "is_exception": False,
                "additional_info": {"reasoning": "Fixed.", "evidence": "Authored."},
            }
        )
        scope = (
            RuleWorkflowScopeBuilder()
            .with_fixed_exception(decision)
            .with_exception_steps(1)
            .build()
        )

        with self.assertRaisesRegex(FlowValidationError, "must not combine"):
            self.sut.validate(scope)
