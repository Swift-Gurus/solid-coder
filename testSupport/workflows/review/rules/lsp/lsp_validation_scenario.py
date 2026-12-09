"""Defines the canonical LSP rule validation scenario."""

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

LSP_VALIDATION_SCENARIO = RuleValidationScenario(
    workflow_id="lsp",
    rule_path=PROJECT_ROOT / "references" / "principles" / "LSP" / "rule.md",
    fixture_path=PROJECT_ROOT
    / "testSupport/flow-engine/rules/lsp/fixtures/fixture-1.swift",
    analysis=[
        RuleAnalysisExpectation(
            step_id="analyze_substitutability",
            output={
                "has_inheritance": False,
                "relationship_terms": ["MediaPlayer"],
                "contract_implementations": [
                    {
                        "member": "reset",
                        "classification": "FATAL",
                        "evidence": "LSP_SHARED_ANALYSIS_EVIDENCE",
                    }
                ],
            },
        ),
    ],
    metrics=[
        RuleMetricExpectation(
            step_id="type_checks",
            metric_id="LSP-1",
            detection_id="LSP-1",
            detection_name="Type Check Count",
            value=0,
            severity="COMPLIANT",
            mcp_owned=True,
        ),
        RuleMetricExpectation(
            step_id="contract_violations",
            metric_id="LSP-2",
            detection_id="LSP-2",
            detection_name="Contract Compliance",
            value=0,
            severity="COMPLIANT",
            mcp_owned=True,
        ),
        RuleMetricExpectation(
            step_id="fatal_calls",
            metric_id="LSP-3",
            observation_id="fatal_calls",
            detection_id="LSP-3",
            detection_name="Empty Methods",
            value=1,
            severity="SEVERE",
            mcp_owned=True,
        ),
    ],
    final_severity="SEVERE",
    has_exception_step=False,
    extra_model_steps=["classify_exception"],
)
