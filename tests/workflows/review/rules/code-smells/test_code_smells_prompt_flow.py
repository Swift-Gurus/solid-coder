import sys
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(_PROJECT_ROOT / "mcp-server"))

from testSupport.workflows.review.rules.code_smells.code_smells_validation_scenario import (
    CODE_SMELLS_VALIDATION_SCENARIO,
)
from testSupport.workflows.review.rules.code_smells.code_smells_workflow_runner_factory import (
    CodeSmellsWorkflowRunnerFactory,
)
from testSupport.workflows.review.validation.rule_validation_flow_case import (
    RuleValidationFlowCase,
)
from testSupport.workflows.review.validation.source_identity_rule_workflow_starter_factory import (
    SourceIdentityRuleWorkflowStarterFactory,
)

"""
solid-name: TestCodeSmellsPromptFlow
solid-category: integration-test
solid-spec: [SPEC-066, SPEC-083]
solid-description: Verifies the single classification step, canonical instructions, and absence of a rule-wide exception for the Code Smells workflow.
"""


class TestCodeSmellsPromptFlow(RuleValidationFlowCase):
    __test__ = True
    PROJECT_ROOT = _PROJECT_ROOT
    SCENARIO = CODE_SMELLS_VALIDATION_SCENARIO
    STARTERS = SourceIdentityRuleWorkflowStarterFactory()
    RUNNERS = CodeSmellsWorkflowRunnerFactory()

    def test_exposes_only_model_owned_steps_and_one_exception(self):
        checkpoint = self.harness.runner.complete()
        self.assertEqual(checkpoint.step_ids, ["classify_declarations"])
        self.assertNotIn(self.harness.fixture.source, checkpoint.prompts[0])
        self.assertIn(self.harness.fixture.name, checkpoint.prompts[0])
        self.assertFalse((self.harness.project_root / "Unwritten.swift").exists())

    def test_uses_canonical_rule_detection_and_exception_instructions(self):
        checkpoint = self.harness.runner.complete()
        prompt = checkpoint.prompts[0]
        for wording in [
            "business logic",
            "build-system DSL",
            "implemented_contract",
            "supporting_helper",
            "cohesive_contract",
            "consumes",
        ]:
            self.assertIn(wording, prompt)
        self.assertNotIn("Count static", prompt)
        self.assertNotIn("Count top-level", prompt)
        self.assertNotIn("classify_exception", checkpoint.step_ids)

    def test_rule_declares_no_exception_decision(self):
        checkpoint = self.harness.runner.complete()
        result = self.harness.results.rule_result(checkpoint.run_id)
        self.assertIsNone(result.exception)
