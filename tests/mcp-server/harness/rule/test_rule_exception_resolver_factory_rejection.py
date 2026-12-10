import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "mcp-server"))

from harness.rule.rule_exception_decision import RuleExceptionDecision
from harness.rule.rule_exception_declaration import RuleExceptionDeclaration
from harness.rule.rule_exception_resolver_factory import RuleExceptionResolverFactory
from harness.serialization.pydantic_model_decoder import PydanticModelDecoder

from testSupport.harness.rule.fake_completed_step_outputs_resolver import (
    FakeCompletedStepOutputsResolver,
)

"""
solid-name: TestRuleExceptionResolverFactoryRejection
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Verifies exception resolver creation rejects a step or fixed exception source whose required payload is missing, naming the declared kind.
"""


class TestRuleExceptionResolverFactoryRejection(unittest.TestCase):
    def setUp(self) -> None:
        self.sut = RuleExceptionResolverFactory(
            FakeCompletedStepOutputsResolver({}),
            PydanticModelDecoder(model_type=RuleExceptionDecision),
        )

    def test_step_kind_without_step_id_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "step"):
            self.sut.make(RuleExceptionDeclaration(kind="step"))

    def test_fixed_kind_without_decision_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "fixed"):
            self.sut.make(RuleExceptionDeclaration(kind="fixed"))
