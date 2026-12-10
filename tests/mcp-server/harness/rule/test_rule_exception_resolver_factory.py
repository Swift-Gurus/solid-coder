import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "mcp-server"))

from harness.flow.flow_validation_error import FlowValidationError
from harness.rule.rule_exception_decision import RuleExceptionDecision
from harness.rule.rule_exception_declaration import RuleExceptionDeclaration
from harness.rule.rule_exception_resolver_factory import RuleExceptionResolverFactory
from harness.run.run_state import RunState
from harness.serialization.pydantic_model_decoder import PydanticModelDecoder

from testSupport.harness.rule.fake_completed_step_outputs_resolver import (
    FakeCompletedStepOutputsResolver,
)

_INFO = {"reasoning": "Because.", "evidence": "Source."}

"""
solid-name: TestRuleExceptionResolverFactory
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Verifies each declared exception source resolves to the matching outcome and that a rule without a source is not excepted and records no decision.
"""


class TestRuleExceptionResolverFactory(unittest.TestCase):
    def setUp(self) -> None:
        self.run_state = RunState(
            completed={}, running=[], turn_count=0, status="running"
        )
        self.sut = RuleExceptionResolverFactory(
            FakeCompletedStepOutputsResolver(
                {
                    "classify": {"is_exception": True, "additional_info": _INFO},
                    "broken": {"is_exception": "maybe", "additional_info": _INFO},
                }
            ),
            PydanticModelDecoder(model_type=RuleExceptionDecision),
        )

    def test_undeclared_source_is_not_excepted_and_has_no_decision(self) -> None:
        outcome = self.sut.make(RuleExceptionDeclaration(kind="none")).resolve(
            self.run_state
        )

        self.assertFalse(outcome.is_excepted)
        self.assertIsNone(outcome.decision)

    def test_none_kind_with_step_id_is_not_excepted_and_has_no_decision(
        self,
    ) -> None:
        outcome = self.sut.make(
            RuleExceptionDeclaration(kind="none", step_id="classify")
        ).resolve(self.run_state)

        self.assertFalse(outcome.is_excepted)
        self.assertIsNone(outcome.decision)

    def test_fixed_source_returns_the_authored_decision(self) -> None:
        decision = RuleExceptionDecision.model_validate(
            {"is_exception": False, "additional_info": _INFO}
        )

        outcome = self.sut.make(
            RuleExceptionDeclaration(kind="fixed", fixed_decision=decision)
        ).resolve(self.run_state)

        self.assertEqual(outcome.decision, decision)
        self.assertFalse(outcome.is_excepted)

    def test_step_source_decodes_the_completed_step_output(self) -> None:
        outcome = self.sut.make(
            RuleExceptionDeclaration(kind="step", step_id="classify")
        ).resolve(self.run_state)

        self.assertTrue(outcome.is_excepted)
        self.assertEqual(outcome.decision.additional_info.reasoning, "Because.")

    def test_step_source_with_invalid_output_raises_flow_validation_error_naming_the_step(
        self,
    ) -> None:
        resolver = self.sut.make(
            RuleExceptionDeclaration(kind="step", step_id="broken")
        )

        with self.assertRaisesRegex(FlowValidationError, "exception step 'broken'"):
            resolver.resolve(self.run_state)
