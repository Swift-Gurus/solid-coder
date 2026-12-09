from __future__ import annotations

import sys
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(_PROJECT_ROOT / "mcp-server"))

from testSupport.workflows.review.rules.ocp.ocp_validation_scenario import (
    OCP_VALIDATION_SCENARIO,
)
from testSupport.workflows.review.validation.rule_prompt_schema_reader import (
    RulePromptSchemaReader,
)
from testSupport.workflows.review.validation.rule_validation_flow_case import (
    RuleValidationFlowCase,
)

"""
solid-name: TestOCPSchemaFlow
solid-category: integration-test
solid-spec: [SPEC-039, SPEC-079, SPEC-083]
solid-description: Verifies that the open-closed rule defines its outputs and dependency classifications in the response schema.
"""


class TestOCPSchemaFlow(RuleValidationFlowCase):
    __test__ = True
    PROJECT_ROOT = _PROJECT_ROOT
    SCENARIO = OCP_VALIDATION_SCENARIO

    def test_model_prompt_defines_ocp_outputs_in_the_response_schema(self) -> None:
        checkpoint = self.harness.runner.analyze()
        prompts = dict(zip(checkpoint.step_ids, checkpoint.prompts, strict=True))
        self.assertEqual(set(prompts), {"analyze_dependencies", "classify_exception"})
        reader = RulePromptSchemaReader()

        for step_id, prompt in prompts.items():
            with self.subTest(step=step_id):
                instructions, descriptions = reader.read(prompt)
                self.assertTrue(descriptions)
                for name, description in descriptions.items():
                    with self.subTest(field=name):
                        self.assertTrue(description.strip())
                        self.assertNotIn(f"- `{name.rsplit('.', 1)[-1]}`", instructions)

    def test_model_prompt_distinguishes_how_dependencies_are_acquired(self) -> None:
        started = self.harness.starter.start()
        _, descriptions = RulePromptSchemaReader().read(started.steps[0].prompt)

        classification = descriptions["dependencies.classification"]
        self.assertIn("ABSTRACT means protocol-typed and injected", classification)
        self.assertIn(
            "DIRECT_INJECTED means a concrete dependency supplied directly",
            classification,
        )
        self.assertIn(
            "A concrete default argument at that boundary remains injected",
            classification,
        )
        self.assertIn(
            "DIRECT_NON_INJECTED means a concrete dependency acquired internally",
            classification,
        )
        self.assertIn(
            "a hidden concrete default created inside the unit", classification
        )
        self.assertIn(
            "INDIRECT means a concrete dependency reached only through another dependency",
            classification,
        )
        self.assertIn(
            "False when it only stores or mutates its own data",
            descriptions["dependencies.has_side_effecting_behavior"],
        )
