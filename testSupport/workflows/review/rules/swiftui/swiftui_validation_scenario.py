"""Defines the canonical SwiftUI rule validation scenario."""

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


def _observation(
    classification: str, location: str, reasoning: str, evidence: str
) -> dict:
    return {
        "classification": classification,
        "location": location,
        "is_exception": False,
        "reasoning": reasoning,
        "evidence": evidence,
    }


def _behavior(
    classification: str, location: str, reasoning: str, evidence: str
) -> dict:
    return {
        "classification": classification,
        "location": location,
        "is_preview": False,
        "reasoning": reasoning,
        "evidence": evidence,
    }


def _view_property(
    location: str,
    deepest_path: list[str],
    expressions: list[str],
    reasoning: str,
    evidence: str,
) -> dict:
    return {
        "location": location,
        "deepest_path": deepest_path,
        "expressions": expressions,
        "is_preview": False,
        "is_app_entry_point": False,
        "reasoning": reasoning,
        "evidence": evidence,
    }


def _modifier_chain(
    location: str, modifiers: list[str], reasoning: str, evidence: str
) -> dict:
    return {
        "location": location,
        "modifiers": modifiers,
        "is_preview": False,
        "is_nested_child": True,
        "reasoning": reasoning,
        "evidence": evidence,
    }


SWIFTUI_VALIDATION_SCENARIO = RuleValidationScenario(
    workflow_id="swiftui",
    rule_path=PROJECT_ROOT / "references" / "coding" / "apple" / "SwiftUI" / "rule.md",
    fixture_path=PROJECT_ROOT
    / "testSupport/flow-engine/rules/swiftui/fixtures/fixture-1.swift",
    analysis=[
        RuleAnalysisExpectation(
            step_id="classify_countable_observations",
            output={
                "preview_limitations": [],
                "preview_facts": [
                    {
                        "is_preview": False,
                        "is_file_scope": True,
                        "has_preview": False,
                        "reasoning": "The reviewed production view has no preview in the supplied source.",
                        "evidence": "DashboardView is declared at file scope; the file has no #Preview or PreviewProvider.",
                    }
                ],
                "observations": [
                    _observation(
                        "BAD_CONTAINER_ACCESSIBILITY",
                        "DashboardView.body.HStack",
                        "The container identifier lacks accessibilityElement.",
                        "HStack applies accessibilityIdentifier directly.",
                    ),
                    _observation(
                        "FIXED_FRAME",
                        "DashboardView.body.TextField",
                        "The child uses literal width and height values.",
                        ".frame(width: 240, height: 44)",
                    ),
                    _observation(
                        "OVER_ISOLATED",
                        "DashboardViewModel",
                        "The globally isolated model contains background-safe work.",
                        "@MainActor type contains fetchRows().",
                    ),
                ],
            },
        ),
        RuleAnalysisExpectation(
            step_id="classify_extrema_observations",
            output={
                "limitations": [],
                "view_properties": [
                    _view_property(
                        "DashboardView.body",
                        ["VStack", "HStack"],
                        [
                            "VStack",
                            "HStack",
                            "Text",
                            "Image",
                            "Button",
                            "TextField",
                            "Text",
                            "Divider",
                        ],
                        "The body contains the deepest builder tree.",
                        "VStack > HStack in body.",
                    ),
                    _view_property(
                        "DashboardView.emptyState",
                        ["VStack"],
                        ["VStack", "Text"],
                        "The helper contains one shallow container.",
                        "VStack with Text in emptyState.",
                    ),
                ],
                "modifier_chains": [
                    _modifier_chain(
                        "DashboardView.body.TextField",
                        ["textFieldStyle", "frame"],
                        "The nested child has two modifiers.",
                        "TextField applies textFieldStyle and frame.",
                    ),
                    _modifier_chain(
                        "DashboardView.body.HStack",
                        ["accessibilityElement", "accessibilityIdentifier"],
                        "A second child has the same maximum.",
                        "HStack applies accessibility modifiers.",
                    ),
                ],
            },
        ),
        RuleAnalysisExpectation(
            step_id="classify_view_purity",
            output={
                "limitations": [],
                "behaviors": [
                    _behavior(
                        "TRANSFORM",
                        "DashboardView.filteredRows",
                        "The property filters domain data.",
                        "viewModel.rows.filter { query.isEmpty || $0.contains(query) }",
                    ),
                    _behavior(
                        "FORMAT",
                        "DashboardView.body",
                        "The body builds a formatted string outside SwiftUI formatting.",
                        'Text(filteredRows.joined(separator: ", "))',
                    ),
                    _behavior(
                        "ACTION_FORWARDING",
                        "DashboardView.body.Button.Task",
                        "The closure only forwards the action.",
                        "try? await viewModel.load()",
                    ),
                ],
            },
        ),
    ],
    metrics=[
        RuleMetricExpectation(
            step_id="body_nesting_depth",
            metric_id="SUI-1",
            detection_id="SUI-1",
            detection_name="Builder Nesting Depth",
            value=2,
            severity="SEVERE",
            mcp_owned=True,
        ),
        RuleMetricExpectation(
            step_id="view_expression_count",
            metric_id="SUI-2",
            detection_id="SUI-2",
            detection_name="View Expression Count",
            value=8,
            severity="SEVERE",
            mcp_owned=True,
        ),
        RuleMetricExpectation(
            step_id="max_modifier_chain",
            metric_id="SUI-3",
            detection_id="SUI-3",
            detection_name="Modifier Chain Length",
            value=2,
            severity="SEVERE",
            mcp_owned=True,
        ),
        RuleMetricExpectation(
            step_id="impure_count",
            metric_id="SUI-4",
            detection_id="SUI-4",
            detection_name="View Purity",
            value=2,
            severity="SEVERE",
            mcp_owned=True,
        ),
        RuleMetricExpectation(
            step_id="vm_injection_style",
            metric_id="SUI-5",
            detection_id="SUI-5",
            detection_name="ViewModel Injection",
            value="concrete",
            severity="SEVERE",
        ),
        RuleMetricExpectation(
            step_id="preview_only_count",
            metric_id="SUI-6",
            detection_id="SUI-6",
            detection_name="Preview-Only View Containment",
            value=0,
            severity="COMPLIANT",
            mcp_owned=True,
        ),
        RuleMetricExpectation(
            step_id="views_without_preview_count",
            metric_id="SUI-7",
            detection_id="SUI-7",
            detection_name="Preview Coverage",
            value=1,
            severity="SEVERE",
            mcp_owned=True,
        ),
        RuleMetricExpectation(
            step_id="bad_accessibility_count",
            metric_id="SUI-8",
            detection_id="SUI-8",
            detection_name="Accessibility Identifier on Containers",
            value=1,
            severity="SEVERE",
            mcp_owned=True,
        ),
        RuleMetricExpectation(
            step_id="fixed_frame_count",
            metric_id="SUI-9",
            detection_id="SUI-9",
            detection_name="Adaptive Sizing",
            value=1,
            severity="SEVERE",
            mcp_owned=True,
        ),
        RuleMetricExpectation(
            step_id="over_isolated_count",
            metric_id="SUI-10",
            detection_id="SUI-10",
            detection_name="Actor Isolation Granularity",
            value=1,
            severity="SEVERE",
            mcp_owned=True,
        ),
    ],
    final_severity="SEVERE",
    included_file_extensions=[".swift"],
    included_unit_kinds=["struct"],
    included_tags=["swiftui", "view"],
)
