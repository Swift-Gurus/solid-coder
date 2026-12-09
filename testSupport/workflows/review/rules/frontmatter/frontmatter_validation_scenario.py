"""Defines the canonical Frontmatter rule validation scenario."""

from pathlib import Path

from harness.rule.rule_scope import RuleScope

from testSupport.workflows.review.expectations.rule_metric_expectation import (
    RuleMetricExpectation,
)
from testSupport.workflows.review.validation.rule_validation_scenario import (
    RuleValidationScenario,
)

PROJECT_ROOT = Path(__file__).resolve().parents[5]

FRONTMATTER_VALIDATION_SCENARIO = RuleValidationScenario(
    workflow_id="frontmatter",
    rule_path=PROJECT_ROOT / "references" / "principles" / "frontmatter" / "rule.md",
    fixture_path=PROJECT_ROOT
    / "testSupport/flow-engine/rules/frontmatter/fixtures/fixture-1.swift",
    analysis=[],
    metrics=[
        RuleMetricExpectation(
            step_id="missing_frontmatter_count",
            metric_id="FM-1",
            detection_id="FM-1",
            detection_name="Missing Frontmatter",
            value=1,
            severity="SEVERE",
            mcp_owned=True,
        ),
        RuleMetricExpectation(
            step_id="name_mismatch_count",
            metric_id="FM-2",
            detection_id="FM-2",
            detection_name="Name Mismatch",
            value=0,
            severity="COMPLIANT",
            mcp_owned=True,
        ),
        RuleMetricExpectation(
            step_id="invalid_category_count",
            metric_id="FM-3",
            detection_id="FM-3",
            detection_name="Invalid Category",
            value=0,
            severity="COMPLIANT",
            mcp_owned=True,
        ),
        RuleMetricExpectation(
            step_id="incorrect_stack_count",
            metric_id="FM-4",
            detection_id="FM-4",
            detection_name="Incorrect Stack",
            value=0,
            severity="COMPLIANT",
            mcp_owned=True,
        ),
        RuleMetricExpectation(
            step_id="bad_description_count",
            metric_id="FM-5",
            detection_id="FM-5",
            detection_name="Bad Description",
            value=0,
            severity="COMPLIANT",
            mcp_owned=True,
        ),
    ],
    final_severity="SEVERE",
    rule_scope=RuleScope.FILE,
    has_authored_exceptions=False,
    has_exception_step=False,
)
