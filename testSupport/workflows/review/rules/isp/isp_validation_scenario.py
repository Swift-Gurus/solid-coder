"""Defines the canonical ISP rule validation scenario."""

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

ISP_VALIDATION_SCENARIO = RuleValidationScenario(
    workflow_id="isp",
    rule_path=PROJECT_ROOT / "references/principles/ISP/rule.md",
    fixture_path=PROJECT_ROOT
    / "testSupport/flow-engine/rules/isp/fixtures/fixture-1.swift",
    analysis=[
        RuleAnalysisExpectation(step_id="classify_members", output={}),
    ],
    metrics=[
        RuleMetricExpectation(
            step_id="width",
            metric_id="ISP-1",
            detection_id="ISP-1",
            detection_name="Protocol Width",
            value=10,
            severity="SEVERE",
            mcp_owned=True,
        ),
        RuleMetricExpectation(
            step_id="responsibilities",
            metric_id="ISP-3",
            detection_id="ISP-3",
            detection_name="Independent Responsibilities",
            value=2,
            severity="COMPLIANT",
            mcp_owned=True,
        ),
        RuleMetricExpectation(
            step_id="stakeholders",
            metric_id="ISP-5",
            detection_id="ISP-5",
            detection_name="Stakeholders",
            value=1,
            severity="COMPLIANT",
            mcp_owned=True,
        ),
    ],
    final_severity="SEVERE",
    included_unit_kinds=["protocol", "extension"],
)
