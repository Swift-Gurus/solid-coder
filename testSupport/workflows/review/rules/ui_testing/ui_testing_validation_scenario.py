"""Defines the canonical UI Testing rule validation scenario."""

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

_SYNC_SITES = (
    "testCheckoutTitle Shop tap",
    "testCheckoutTitle Cart tap",
    "testCheckoutTitle Checkout tap",
    "testCheckoutTitle Thread.sleep",
    "testCheckoutTitle Checkout exists assertion",
    "testCheckoutButton Shop tap",
    "testCheckoutButton Cart tap",
    "testCheckoutButton Checkout tap",
    "testCheckoutButton Pay exists assertion",
)

_IDENTIFIER_SITES = (
    'buttons["Shop"] in testCheckoutTitle',
    'buttons["Cart"] in testCheckoutTitle',
    'buttons["Checkout"] in testCheckoutTitle',
    'staticTexts["Checkout"] in testCheckoutTitle',
    'buttons["Shop"] in testCheckoutButton',
    'buttons["Cart"] in testCheckoutButton',
    'buttons["Checkout"] in testCheckoutButton',
    'buttons["Pay"] in testCheckoutButton',
)

UI_TESTING_VALIDATION_SCENARIO = RuleValidationScenario(
    workflow_id="ui-testing",
    rule_path=PROJECT_ROOT
    / "references"
    / "validators"
    / "apple"
    / "ui-testing"
    / "rule.md",
    fixture_path=PROJECT_ROOT
    / "testSupport/flow-engine/rules/ui-testing/fixtures/fixture-1.swift",
    analysis=[
        RuleAnalysisExpectation(
            step_id="classify_ui_test_observations",
            output={
                "observations": [
                    *(
                        {
                            "classification": "FLOW_VIOLATION",
                            "location": method,
                            "is_exception": False,
                            "reasoning": "The test inlines a three-step navigation flow.",
                            "evidence": "Shop, Cart, and Checkout taps occur directly in the test.",
                        }
                        for method in (
                            "CheckoutUITests.testCheckoutTitle",
                            "CheckoutUITests.testCheckoutButton",
                        )
                    ),
                    {
                        "classification": "BASE_CLASS_VIOLATION",
                        "location": "CheckoutUITests",
                        "is_exception": False,
                        "reasoning": "The suite directly owns app launch lifecycle.",
                        "evidence": "CheckoutUITests inherits XCTestCase and launches app in setUp().",
                    },
                    {
                        "classification": "GROUPING_VIOLATION",
                        "location": "CheckoutUITests checkout-state methods",
                        "is_exception": False,
                        "reasoning": "Two tests repeat the same flow to assert one property each.",
                        "evidence": "testCheckoutTitle and testCheckoutButton repeat Shop/Cart/Checkout.",
                    },
                    *(
                        {
                            "classification": "SYNC_VIOLATION",
                            "location": f"synchronization-site-{index}",
                            "is_exception": False,
                            "reasoning": "The interaction or assertion has no condition wait.",
                            "evidence": evidence,
                        }
                        for index, evidence in enumerate(_SYNC_SITES, start=1)
                    ),
                    *(
                        {
                            "classification": "IDENTIFIER_VIOLATION",
                            "location": f"identifier-site-{index}",
                            "is_exception": False,
                            "reasoning": "The element query uses a raw string identifier.",
                            "evidence": evidence,
                        }
                        for index, evidence in enumerate(_IDENTIFIER_SITES, start=1)
                    ),
                ],
            },
        ),
    ],
    metrics=[
        RuleMetricExpectation(
            step_id="flow_violations",
            metric_id="UITEST-1",
            detection_id="UITEST-1",
            detection_name="Flow Encapsulation",
            value=2,
            severity="SEVERE",
            mcp_owned=True,
        ),
        RuleMetricExpectation(
            step_id="base_class_violations",
            metric_id="UITEST-2",
            detection_id="UITEST-2",
            detection_name="Base Class Structure",
            value=1,
            severity="SEVERE",
            mcp_owned=True,
        ),
        RuleMetricExpectation(
            step_id="grouping_violations",
            metric_id="UITEST-3",
            detection_id="UITEST-3",
            detection_name="Assertion Grouping",
            value=1,
            severity="SEVERE",
            mcp_owned=True,
        ),
        RuleMetricExpectation(
            step_id="sync_violations",
            metric_id="UITEST-4",
            detection_id="UITEST-4",
            detection_name="Synchronization",
            value=9,
            severity="SEVERE",
            mcp_owned=True,
        ),
        RuleMetricExpectation(
            step_id="identifier_violations",
            metric_id="UITEST-5",
            detection_id="UITEST-5",
            detection_name="Typed Identifiers",
            value=8,
            severity="SEVERE",
            mcp_owned=True,
        ),
    ],
    final_severity="SEVERE",
    rule_scope=RuleScope.FILE,
    included_file_extensions=[".swift"],
    included_tags=["ui-test"],
)
