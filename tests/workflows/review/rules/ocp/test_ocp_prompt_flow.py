from __future__ import annotations

import sys
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(_PROJECT_ROOT / "mcp-server"))

from testSupport.workflows.review.rules.ocp.ocp_validation_scenario import (
    OCP_VALIDATION_SCENARIO,
)
from testSupport.workflows.review.validation.rule_validation_flow_case import (
    RuleValidationFlowCase,
)

"""
solid-name: TestOCPPromptFlow
solid-category: integration-test
solid-spec: [SPEC-039, SPEC-079, SPEC-083]
solid-description: Verifies the dependency analysis and exception instructions presented to the model by the open-closed rule.
"""


class TestOCPPromptFlow(RuleValidationFlowCase):
    __test__ = True
    PROJECT_ROOT = _PROJECT_ROOT
    SCENARIO = OCP_VALIDATION_SCENARIO

    def test_dependency_analysis_is_reused_without_prompt_reserialization(self) -> None:
        started = self.harness.starter.start()

        self.assertEqual(
            [step.step_id for step in started.steps],
            ["analyze_dependencies"],
        )
        dependency_analysis = self.harness.orchestrator.flow_next(
            {
                started.steps[0].instance_id: self.SCENARIO.analysis[0].output,
            }
        )

        self.assertEqual(
            {step.step_id for step in dependency_analysis.steps},
            {"classify_exception"},
        )
        self.assertTrue(
            all(
                "OCP_USER_DEFAULTS_EVIDENCE" not in step.prompt
                and "OCP_NOTIFICATION_CENTER_EVIDENCE" not in step.prompt
                for step in dependency_analysis.steps
            )
        )
        exception_step = next(
            step
            for step in dependency_analysis.steps
            if step.step_id == "classify_exception"
        )
        self.assertIn("no dependencies and no", exception_step.prompt)
        self.assertIn("Pure data structures", exception_step.prompt)
        self.assertIn("ENTIRE class is exempt", exception_step.prompt)

    def test_uses_canonical_rule_detection_and_exception_instructions(self) -> None:
        started = self.harness.starter.start()
        analysis_prompt = started.steps[0].prompt

        self.assertIn("Analyze each dependency exactly once.", analysis_prompt)
        self.assertIn("Trace how the unit obtains the dependency.", analysis_prompt)
        self.assertIn("Do not include ordinary validation branches", analysis_prompt)

        advanced = self.harness.orchestrator.flow_next(
            {
                started.steps[0].instance_id: self.SCENARIO.analysis[0].output,
            }
        )
        exception_prompt = advanced.steps[0].prompt
        self.assertIn("ENTIRE class is exempt from OCP-1 and", exception_prompt)
        self.assertIn("Do NOT flag individual instantiations", exception_prompt)
        self.assertIn("API is not owned by dev", exception_prompt)
        self.assertIn("cannot be subclassed or instantiated", exception_prompt)
        self.assertIn("Test code intentionally uses", exception_prompt)
