"""Defines the canonical SRP rule validation scenario."""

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

SRP_VALIDATION_SCENARIO = RuleValidationScenario(
    workflow_id="srp",
    rule_path=PROJECT_ROOT / "references" / "principles" / "SRP" / "rule.md",
    fixture_path=PROJECT_ROOT
    / "testSupport/flow-engine/rules/srp/fixtures/fixture-1.swift",
    analysis=[
        RuleAnalysisExpectation(
            step_id="classify_actions",
            output={
                "exception": {
                    "is_exception": False,
                    "reasoning": "The unit owns persistence and presentation behavior.",
                    "evidence": "The unit creates and uses its own collaborators.",
                },
                "actions": [
                    {
                        "method": "init",
                        "action": "initialize",
                        "is_lifecycle": True,
                        "reasoning": "The initializer stores injected dependencies.",
                        "evidence": "self.storage = storage; self.cache = cache",
                    },
                    *[
                        {
                            "method": method,
                            "action": method,
                            "is_lifecycle": False,
                            "reasoning": f"{method} has an independently meaningful outcome.",
                            "evidence": f"{method} source body",
                        }
                        for method in (
                            "save",
                            "load",
                            "invalidate",
                            "render",
                            "format",
                            "present",
                        )
                    ],
                ],
            },
        ),
        RuleAnalysisExpectation(
            step_id="classify_variable_usage",
            output={
                "method_variable_usage": [
                    {
                        "method": "init",
                        "variables": ["storage", "cache", "template", "formatter"],
                        "is_lifecycle": True,
                        "is_orchestrator": False,
                        "reasoning": "Initialization connects all fields but is lifecycle behavior.",
                        "evidence": "The initializer assigns all four stored properties.",
                    },
                    *[
                        {
                            "method": method,
                            "variables": ["storage", "cache"],
                            "is_lifecycle": False,
                            "is_orchestrator": False,
                            "reasoning": "Both fields contribute to one data-access outcome.",
                            "evidence": f"{method} directly accesses storage and cache.",
                        }
                        for method in ("save", "load", "invalidate")
                    ],
                    {
                        "method": "render",
                        "variables": ["template", "formatter"],
                        "is_lifecycle": False,
                        "is_orchestrator": False,
                        "reasoning": "Both fields produce one rendered result.",
                        "evidence": "template.replacingOccurrences uses formatter.string",
                    },
                    {
                        "method": "format",
                        "variables": ["formatter"],
                        "is_lifecycle": False,
                        "is_orchestrator": False,
                        "reasoning": "The method configures and uses the formatter.",
                        "evidence": "formatter.minimumFractionDigits; formatter.string",
                    },
                    {
                        "method": "present",
                        "variables": ["template"],
                        "is_lifecycle": False,
                        "is_orchestrator": False,
                        "reasoning": "The template renders each displayed item.",
                        "evidence": "items.map { template.replacingOccurrences(...) }",
                    },
                ],
            },
        ),
        RuleAnalysisExpectation(
            step_id="classify_stakeholders",
            output={
                "stakeholders": [
                    {
                        "stakeholder": "data access",
                        "methods": ["save", "load", "invalidate"],
                        "reasoning": "Persistence changes drive these methods.",
                        "evidence": "UserDefaults and cache behavior.",
                    },
                    {
                        "stakeholder": "presentation",
                        "methods": ["render", "format", "present"],
                        "reasoning": "Presentation changes drive these methods.",
                        "evidence": "Template and number formatting behavior.",
                    },
                ],
            },
        ),
    ],
    metrics=[
        RuleMetricExpectation(
            step_id="verb_count",
            metric_id="SRP-1",
            detection_id="SRP-1",
            detection_name="Verb Count",
            value=6,
            severity="SEVERE",
            mcp_owned=True,
        ),
        RuleMetricExpectation(
            step_id="cohesion_groups",
            metric_id="SRP-2",
            detection_id="SRP-2",
            detection_name="Cohesion Groups",
            value=2,
            severity="SEVERE",
            mcp_owned=True,
        ),
        RuleMetricExpectation(
            step_id="stakeholder_count",
            metric_id="SRP-3",
            detection_id="SRP-3",
            detection_name="Stakeholder Count",
            value=2,
            severity="SEVERE",
            mcp_owned=True,
        ),
    ],
    final_severity="SEVERE",
    has_exception_step=False,
    included_unit_kinds=[
        "class",
        "struct",
        "enum",
        "extension",
        "actor",
        "function",
    ],
)

_CLASSIFY_ACTIONS = SRP_VALIDATION_SCENARIO.analysis[0]

SRP_EXCEPTED_SCENARIO = SRP_VALIDATION_SCENARIO.model_copy(
    update={
        "fixture_path": PROJECT_ROOT
        / "testSupport/flow-engine/rules/srp/fixtures/fixture-2.swift",
        "analysis": [
            _CLASSIFY_ACTIONS.model_copy(
                update={
                    "output": {
                        **_CLASSIFY_ACTIONS.output,
                        "exception": {
                            "is_exception": True,
                            "reasoning": "Every dependency is protocol-typed and injected.",
                            "evidence": "The unit only delegates to its injected collaborators.",
                        },
                    }
                }
            ),
            *SRP_VALIDATION_SCENARIO.analysis[1:],
        ],
    }
)
