"""
solid-name: test_ocp_validation_flow
solid-category: integration-test
solid-spec: [SPEC-039, SPEC-079]
solid-description: Verifies canonical OCP instructions, typed observations, exception handling, scoring, and audit behavior.
"""

from __future__ import annotations

import sys
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(_PROJECT_ROOT / "mcp-server"))

from testSupport.workflows.review.expectations.rule_analysis_expectation import (
    RuleAnalysisExpectation,
)
from testSupport.workflows.review.expectations.rule_metric_expectation import (
    RuleMetricExpectation,
)
from testSupport.workflows.review.validation.rule_prompt_schema_reader import (
    RulePromptSchemaReader,
)
from testSupport.workflows.review.validation.rule_validation_flow_contract import (
    RuleValidationFlowContract,
)
from testSupport.workflows.review.validation.rule_validation_scenario import (
    RuleValidationScenario,
)


class TestOCPValidationFlow(RuleValidationFlowContract):
    __test__ = True
    PROJECT_ROOT = _PROJECT_ROOT
    SCENARIO = RuleValidationScenario(
        workflow_id="ocp",
        rule_path=_PROJECT_ROOT / "references" / "principles" / "OCP" / "rule.md",
        fixture_path=(
            Path(__file__).resolve().parents[5]
            / "testSupport/flow-engine/rules/ocp/fixtures/fixture-1.swift"
        ),
        analysis=[
            RuleAnalysisExpectation(
                step_id="analyze_dependencies",
                output={
                    "dependencies": [
                        {
                            "name": "UserDefaults.standard",
                            "classification": "DIRECT_NON_INJECTED",
                            "has_business_logic": False,
                            "has_behavioral_dependencies": False,
                            "has_side_effecting_behavior": True,
                            "can_substitute_without_modifying_unit": False,
                            "can_subclass": False,
                            "can_instantiate": True,
                            "reasoning": "The unit directly accesses persistent preferences.",
                            "evidence": "OCP_USER_DEFAULTS_EVIDENCE",
                        },
                        {
                            "name": "NotificationCenter.default",
                            "classification": "DIRECT_NON_INJECTED",
                            "has_business_logic": False,
                            "has_behavioral_dependencies": False,
                            "has_side_effecting_behavior": True,
                            "can_substitute_without_modifying_unit": False,
                            "can_subclass": False,
                            "can_instantiate": True,
                            "reasoning": "The unit directly posts runtime notifications.",
                            "evidence": "OCP_NOTIFICATION_CENTER_EVIDENCE",
                        },
                    ],
                    "hardcoded_behavior_selections": [],
                },
            ),
        ],
        metrics=[
            RuleMetricExpectation(
                step_id="sealed_variation_points",
                metric_id="OCP-1",
                observation_id="direct_non_injected_count",
                detection_id="OCP-1",
                detection_name="Sealed Variation Points",
                value=2,
                severity="SEVERE",
                mcp_owned=True,
            ),
            RuleMetricExpectation(
                step_id="hardcoded_behavior_selection_count",
                metric_id="OCP-1",
                observation_id="hardcoded_behavior_selection_count",
                detection_id="OCP-1",
                detection_name="Sealed Variation Points",
                value=0,
                severity="COMPLIANT",
                mcp_owned=True,
            ),
            RuleMetricExpectation(
                step_id="untestable_concrete_dependencies",
                metric_id="OCP-2",
                observation_id="untestable_concrete_count",
                detection_id="OCP-2",
                detection_name="Testability",
                value=0,
                severity="COMPLIANT",
                mcp_owned=True,
            ),
            RuleMetricExpectation(
                step_id="testable_concrete_dependencies",
                metric_id="OCP-3",
                observation_id="testable_concrete_count",
                detection_id="OCP-2",
                detection_name="Testability",
                value=0,
                severity="COMPLIANT",
                mcp_owned=True,
            ),
        ],
        final_severity="SEVERE",
    )

    def test_dependency_analysis_is_reused_without_prompt_reserialization(self) -> None:
        started = self._start()

        self.assertEqual(
            [step.step_id for step in started.steps],
            ["analyze_dependencies"],
        )
        dependency_analysis = self.sut.flow_next(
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
        self.assertIn(
            "no dependencies and no",
            exception_step.prompt,
        )
        self.assertIn(
            "Pure data structures",
            exception_step.prompt,
        )
        self.assertIn(
            "ENTIRE class is exempt",
            exception_step.prompt,
        )

    def test_uses_canonical_rule_detection_and_exception_instructions(self) -> None:
        started = self._start()
        analysis_prompt = started.steps[0].prompt

        self.assertIn("Analyze each dependency exactly once.", analysis_prompt)
        self.assertIn("Trace how the unit obtains the dependency.", analysis_prompt)
        self.assertIn("Do not include ordinary validation branches", analysis_prompt)

        advanced = self.sut.flow_next(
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

    def test_model_prompt_defines_ocp_outputs_in_the_response_schema(self) -> None:
        checkpoint = self._advance_through_analysis()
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
        started = self._start()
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
