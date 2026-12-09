"""Defines the canonical OCP rule validation scenario."""

from pathlib import Path

from testSupport.workflows.review.expectations.rule_analysis_expectation import (
    RuleAnalysisExpectation,
)
from testSupport.workflows.review.expectations.rule_metric_expectation import (
    RuleMetricExpectation,
)
from testSupport.workflows.review.validation.rule_validation_scenario import (
    RuleValidationScenario,
)

PROJECT_ROOT = Path(__file__).resolve().parents[5]


def _direct_dependency(name: str, reasoning: str, evidence: str) -> dict:
    return {
        "name": name,
        "classification": "DIRECT_NON_INJECTED",
        "has_business_logic": False,
        "has_behavioral_dependencies": False,
        "has_side_effecting_behavior": True,
        "can_substitute_without_modifying_unit": False,
        "can_subclass": False,
        "can_instantiate": True,
        "reasoning": reasoning,
        "evidence": evidence,
    }


OCP_VALIDATION_SCENARIO = RuleValidationScenario(
    workflow_id="ocp",
    rule_path=PROJECT_ROOT / "references" / "principles" / "OCP" / "rule.md",
    fixture_path=PROJECT_ROOT
    / "testSupport/flow-engine/rules/ocp/fixtures/fixture-1.swift",
    analysis=[
        RuleAnalysisExpectation(
            step_id="analyze_dependencies",
            output={
                "dependencies": [
                    _direct_dependency(
                        "UserDefaults.standard",
                        "The unit directly accesses persistent preferences.",
                        "OCP_USER_DEFAULTS_EVIDENCE",
                    ),
                    _direct_dependency(
                        "NotificationCenter.default",
                        "The unit directly posts runtime notifications.",
                        "OCP_NOTIFICATION_CENTER_EVIDENCE",
                    ),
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
