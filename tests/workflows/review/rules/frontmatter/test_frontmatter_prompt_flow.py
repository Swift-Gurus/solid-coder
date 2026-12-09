from __future__ import annotations

import sys
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(_PROJECT_ROOT / "mcp-server"))

from testSupport.workflows.review.rules.frontmatter.frontmatter_validation_scenario import (
    FRONTMATTER_VALIDATION_SCENARIO,
)
from testSupport.workflows.review.validation.rule_validation_flow_case import (
    RuleValidationFlowCase,
)
from testSupport.workflows.review.validation.source_identity_rule_workflow_starter_factory import (
    SourceIdentityRuleWorkflowStarterFactory,
)

"""
solid-name: TestFrontmatterPromptFlow
solid-category: integration-test
solid-spec: [SPEC-039, SPEC-055, SPEC-083]
solid-description: Verifies the frontmatter instructions presented to the model and the absence of a rule-wide exception.
"""


class TestFrontmatterPromptFlow(RuleValidationFlowCase):
    __test__ = True
    PROJECT_ROOT = _PROJECT_ROOT
    SCENARIO = FRONTMATTER_VALIDATION_SCENARIO
    STARTERS = SourceIdentityRuleWorkflowStarterFactory()

    def test_exposes_only_model_owned_steps_and_one_exception(self):
        checkpoint = self.harness.runner.complete()
        self.assertEqual(checkpoint.step_ids, [])
        self.assertEqual(checkpoint.prompts, [])

    def test_uses_canonical_rule_detection_and_exception_instructions(self):
        source = (
            _PROJECT_ROOT
            / "testSupport/flow-engine/rules/frontmatter/fixtures/fixture-2.swift"
        ).read_text()
        ready = self.harness.starter.start_for(source)
        self.assertIsNone(ready.error, ready.error)
        self.assertEqual(
            [step.step_id for step in ready.steps], ["classify_descriptions"]
        )
        prompt = ready.steps[0].prompt
        for phrase in [
            "interface level",
            "implementation changed entirely",
            "IMPLEMENTATION_DETAIL",
            "VAGUE",
            "solid-description",
        ]:
            self.assertIn(phrase, prompt)
        self.assertNotIn(source, prompt)
        self.assertNotIn("Count each", prompt)

    def test_rule_declares_no_exception_decision(self):
        checkpoint = self.harness.runner.complete()
        result = self.harness.results.rule_result(checkpoint.run_id)
        self.assertIsNone(result.exception)
