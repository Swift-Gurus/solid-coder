from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[5] / "mcp-server"))

from testSupport.workflows.review.rules.unit_testing.unit_testing_flow_case import (
    UnitTestingFlowCase,
)

"""
solid-name: TestUnitTestingPromptFlow
solid-category: integration-test
solid-spec: [SPEC-039, SPEC-055, SPEC-083]
solid-description: Verifies the steps and instructions presented to the model by the unit testing rule.
"""


class TestUnitTestingPromptFlow(UnitTestingFlowCase):
    __test__ = True

    def test_exposes_only_model_owned_steps_and_one_exception(self) -> None:
        checkpoint = self.harness.runner.complete()
        self.assertEqual(
            set(checkpoint.step_ids),
            {analysis.step_id for analysis in self.SCENARIO.analysis},
        )
        self.assertNotIn(self.harness.fixture.source, "\n".join(checkpoint.prompts))

    def test_uses_canonical_rule_detection_and_exception_instructions(self) -> None:
        prompts = "\n".join(self.harness.runner.complete().prompts)
        for phrase in [
            "source_kind",
            "SHARED_MUTABLE_STATE",
            "SINGLETON_ACCESS",
            "production or test-defined singleton",
            "Fresh suite",
            "One record per distinct state source",
            "is_performance_test",
            "PARAMETERIZATION",
            "PHASE_COMMENTS",
            "DECOMPOSED_MODEL",
            "waits_for_async_completion",
            "has_suite_mixing_units",
            "has_test_support_logic",
            "dedicated support folders",
            "MISSING_SCENARIO",
            "PARTIAL_SUT_MOCK",
            "REPEATED_INLINE_SETUP",
            "COMPLEX_INLINE_SETUP",
            "REPEATED_TEST_FLOW",
            "XCUIApplication",
        ]:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, prompts)
        self.assertNotIn("SEVERE", prompts)

    def test_rule_declares_no_exception_decision(self) -> None:
        result = self.harness.results.rule_result(self.harness.runner.complete().run_id)
        self.assertIsNone(result.exception)
        self.assertEqual(result.severity, "SEVERE")
