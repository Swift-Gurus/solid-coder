from __future__ import annotations

import sys
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(_PROJECT_ROOT / "mcp-server"))

from testSupport.workflows.review.rules.srp.srp_validation_scenario import (
    SRP_VALIDATION_SCENARIO,
)
from testSupport.workflows.review.validation.rule_prompt_schema_reader import (
    RulePromptSchemaReader,
)
from testSupport.workflows.review.validation.rule_validation_flow_case import (
    RuleValidationFlowCase,
)

"""
solid-name: TestSRPPromptFlow
solid-category: unit-test
solid-spec: [SPEC-039, SPEC-083]
solid-description: Verifies the SRP instructions and response schema presented to the model during classification.
"""


class TestSRPPromptFlow(RuleValidationFlowCase):
    __test__ = True
    PROJECT_ROOT = _PROJECT_ROOT
    SCENARIO = SRP_VALIDATION_SCENARIO

    def test_analysis_is_reused_without_prompt_reserialization(self) -> None:
        checkpoint = self.harness.runner.analyze()
        prompts = "\n".join(checkpoint.prompts)

        self.assertEqual(checkpoint.result.status, "done", checkpoint.result.error)
        self.assertEqual(checkpoint.result.steps, [])
        self.assertNotIn(self.harness.fixture.source, prompts)
        self.assertIn(self.harness.fixture.name, prompts)
        self.assertNotIn("Both fields produce one rendered result.", prompts)

    def test_uses_canonical_rule_detection_and_exception_instructions(self) -> None:
        checkpoint = self.harness.runner.analyze()
        prompts = "\n".join(checkpoint.prompts)

        self.assertIn("primary externally meaningful action", prompts)
        self.assertIn("another independently changeable responsibility", prompts)
        self.assertIn(
            "Record distinct primary actions from different methods separately, "
            "even when their verbs are synonyms.",
            prompts,
        )
        self.assertIn("instance-variable usage of every method", prompts)
        self.assertIn("distinct stakeholders", prompts)
        self.assertIn(
            "every stored property and initializer parameter is protocol-typed", prompts
        )
        self.assertIn("pure delegation without business logic", prompts)
        self.assertIn("every dependency is", prompts)
        self.assertIn("injected through its initializer", prompts)

    def test_model_prompt_defines_srp_outputs_in_the_response_schema(self) -> None:
        checkpoint = self.harness.runner.analyze()
        prompts = dict(zip(checkpoint.step_ids, checkpoint.prompts, strict=True))
        self.assertEqual(
            set(prompts),
            {
                "classify_actions",
                "classify_variable_usage",
                "classify_stakeholders",
            },
        )

        reader = RulePromptSchemaReader()
        for step_id, prompt in prompts.items():
            with self.subTest(step=step_id):
                instructions, descriptions = reader.read(prompt)
                self.assertNotIn("Set `is_lifecycle`", instructions)
                self.assertNotIn("Set `is_orchestrator`", instructions)
                self.assertNotIn("Include nonempty reasoning", instructions)
                self.assertTrue(descriptions)
                for name, description in descriptions.items():
                    with self.subTest(field=name):
                        self.assertTrue(description.strip())
