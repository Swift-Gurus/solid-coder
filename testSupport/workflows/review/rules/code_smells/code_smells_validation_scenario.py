"""Defines the canonical Code Smells rule validation scenario."""

from pathlib import Path

from harness.rule.rule_scope import RuleScope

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

CODE_SMELLS_VALIDATION_SCENARIO = RuleValidationScenario(
    workflow_id="code-smells",
    rule_path=PROJECT_ROOT / "references/principles/code-smells/rule.md",
    fixture_path=PROJECT_ROOT
    / "testSupport/flow-engine/rules/code-smells/fixtures/fixture-1.swift",
    analysis=[RuleAnalysisExpectation(step_id="classify_declarations", output={})],
    metrics=[
        RuleMetricExpectation(
            step_id="static_logic_count",
            metric_id="CS-1",
            detection_id="CS-1",
            detection_name="Static Logic",
            value=1,
            severity="SEVERE",
            mcp_owned=True,
        ),
        RuleMetricExpectation(
            step_id="class_struct_count",
            metric_id="CS-2",
            detection_id="CS-2",
            detection_name="Multiple Types Per File",
            value=2,
            severity="SEVERE",
            mcp_owned=True,
        ),
        RuleMetricExpectation(
            step_id="inline_type_count",
            metric_id="CS-3",
            detection_id="CS-3",
            detection_name="Inline Type Definition",
            value=1,
            severity="SEVERE",
            mcp_owned=True,
        ),
    ],
    final_severity="SEVERE",
    rule_scope=RuleScope.FILE,
    has_authored_exceptions=False,
    has_exception_step=False,
)
