"""Defines the canonical Unit Testing rule validation scenario."""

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

_ANALYSIS = [
    (
        "test_1.classify_test_type",
        {
            "tests": [
                {
                    "location": f"CheckoutTests.{name}",
                    "test_type": "UNIT",
                    "is_performance_test": False,
                    "reasoning": "The method checks local unit-test behavior.",
                    "evidence": f"func {name}() in CheckoutTests: XCTestCase",
                }
                for name in ["test1", "testSave", "testBasic"]
            ]
        },
    ),
    (
        "test_1.classify_shared_test_state",
        {
            "state": [
                {
                    "location": "CheckoutTests.sharedResult",
                    "source_kind": "STATIC_OR_GLOBAL",
                    "violations": ["SHARED_MUTABLE_STATE", "TEST_PROPERTY_NOT_RESET"],
                    "reasoning": "Mutable static storage is shared across test instances.",
                    "evidence": "static var sharedResult = false",
                }
            ],
            "additional_info": {
                "reasoning": "The suite declares shared mutable static state.",
                "evidence": "CheckoutTests declares static var sharedResult = false.",
            },
        },
    ),
    (
        "test_2.classify_test_logic",
        {
            "logic": [
                {
                    "location": "CheckoutTests.test1 conditional",
                    "kind": "CONDITIONAL",
                    "purpose": "TEST_LOGIC",
                    "reasoning": "The assertion executes conditionally.",
                    "evidence": "if service.canCheckout { XCTAssertTrue(service.canCheckout) }",
                }
            ],
            "additional_info": {
                "reasoning": "A conditional controls whether the assertion executes.",
                "evidence": "test1 uses if service.canCheckout { "
                "XCTAssertTrue(service.canCheckout) }.",
            },
        },
    ),
    (
        "test_2.classify_test_phases",
        {
            "phases": [
                {
                    "location": f"CheckoutTests.{name}",
                    "issues": [],
                    "purpose": "TEST_BEHAVIOR",
                    "reasoning": "Setup and verification concern one behavior.",
                    "evidence": f"func {name}()",
                }
                for name in ["test1", "testSave", "testBasic"]
            ],
            "additional_info": {
                "reasoning": "No unrelated behaviors or interleaved independent actions "
                "were identified.",
                "evidence": "test1 and testSave construct a service before checking it; "
                "testBasic configures a formatter before its assertion.",
            },
        },
    ),
    (
        "test_2.classify_test_assertions",
        {
            "assertions": [
                {
                    "location": "CheckoutTests.test1",
                    "issues": ["VACUOUS"],
                    "reasoning": "The condition guarantees the assertion.",
                    "evidence": "if service.canCheckout { XCTAssertTrue(service.canCheckout) }",
                },
                {
                    "location": "CheckoutTests.testBasic",
                    "issues": ["VACUOUS"],
                    "reasoning": "Only the value assigned to the mock is checked.",
                    "evidence": 'mock.formatted = "$10"; XCTAssertEqual(mock.formatted, "$10")',
                },
                {
                    "location": "CheckoutTests.testSave",
                    "issues": ["VACUOUS"],
                    "reasoning": "The assertion compares a value to itself.",
                    "evidence": "XCTAssertEqual(service.total, service.total)",
                },
            ],
            "additional_info": {
                "reasoning": "The total assertion does not constrain the expected "
                "result.",
                "evidence": "testSave calls XCTAssertEqual(service.total, "
                "service.total).",
            },
        },
    ),
    (
        "test_2.classify_test_waiting",
        {
            "waits": [],
            "additional_info": {
                "reasoning": "No sleeps or hardcoded completion delays are present.",
                "evidence": "test1, testSave, and testBasic contain only local "
                "construction, configuration, and assertions.",
            },
        },
    ),
    (
        "test_2.classify_test_organization",
        {
            "files": [
                {
                    "location": "fixture-1.swift",
                    "has_multiple_suites": False,
                    "has_suite_mixing_units": False,
                    "has_test_support_logic": True,
                    "reasoning": "The file defines a mock beside one suite exercising CheckoutService.",
                    "evidence": "test1 and testSave use CheckoutService; testBasic uses only "
                    "MockPriceFormatter.",
                }
            ],
            "supporting_declarations": [
                {
                    "location": "fixture-1.swift:MockPriceFormatter",
                    "is_mixed_with_tests": True,
                    "folder_placement": "OTHER",
                    "reasoning": "The mock is in the suite file outside a support "
                    "folder.",
                    "evidence": "fixture-1.swift defines CheckoutTests and "
                    "MockPriceFormatter.",
                }
            ],
            "folder_verification": {
                "status": "VERIFIED",
                "reasoning": "The fixture path and supporting definition are "
                "available.",
                "evidence": "testSupport/flow-engine/rules/unit-testing/fixtures/fixture-1.swift",
            },
            "additional_info": {
                "reasoning": "The file defines supporting mock logic beside its suite.",
                "evidence": "CheckoutTests.test1 and testSave use CheckoutService; "
                "testBasic uses MockPriceFormatter, which is declared in "
                "fixture-1.swift.",
            },
        },
    ),
    (
        "test_3.classify_test_names",
        {
            "names": [
                {
                    "location": "CheckoutTests.test1",
                    "issues": ["MISSING_SCENARIO", "MISSING_OUTCOME"],
                    "reasoning": "The name states neither condition nor result.",
                    "evidence": "func test1()",
                },
                {
                    "location": "CheckoutTests.testSave",
                    "issues": ["MISSING_SCENARIO", "MISSING_OUTCOME"],
                    "reasoning": "The name only identifies an operation.",
                    "evidence": "func testSave()",
                },
                {
                    "location": "CheckoutTests.testBasic",
                    "issues": ["MISSING_SCENARIO", "MISSING_OUTCOME"],
                    "reasoning": "The name describes no scenario or outcome.",
                    "evidence": "func testBasic()",
                },
            ],
            "additional_info": {
                "reasoning": "Three test names lack descriptive scenarios and outcomes.",
                "evidence": "CheckoutTests declares test1(), testSave(), and testBasic().",
            },
        },
    ),
    (
        "test_3.classify_suite_naming",
        {
            "suites": [
                {
                    "location": "CheckoutTests",
                    "has_inconsistent_pattern": True,
                    "reasoning": "Ordinal, operation-only, and generic names do not form one "
                    "descriptive pattern.",
                    "evidence": "test1(), testSave(), testBasic()",
                },
            ],
            "additional_info": {
                "reasoning": "The suite mixes different descriptive naming structures.",
                "evidence": "CheckoutTests declares test1(), testSave(), and "
                "testBasic().",
            },
        },
    ),
    (
        "test_4.classify_test_double_misuse",
        {
            "usages": [
                {
                    "location": "CheckoutTests.testBasic.mock",
                    "test_type": "UNIT",
                    "misuses": ["UNNECESSARY_DOUBLE"],
                    "reasoning": "The double substitutes simple formatted-value data without I/O.",
                    "evidence": 'final class MockPriceFormatter { var formatted = "" }',
                }
            ],
            "additional_info": {
                "reasoning": "A test double substitutes simple formatted-value data.",
                "evidence": 'MockPriceFormatter only declares var formatted = "".',
            },
        },
    ),
    (
        "test_5.classify_test_setup",
        {
            "patterns": [
                {
                    "location": "CheckoutTests:CheckoutService construction",
                    "issues": ["REPEATED_INLINE_SETUP"],
                    "reasoning": "Two tests repeat inline SUT construction.",
                    "evidence": "test1 and testSave both construct CheckoutService().",
                }
            ],
            "additional_info": {
                "reasoning": "Equivalent SUT construction is repeated inline in "
                "separate tests.",
                "evidence": "test1 and testSave both declare let service = "
                "CheckoutService().",
            },
        },
    ),
    (
        "test_6.classify_test_framework",
        {
            "frameworks": [
                {
                    "location": "fixture-1.swift",
                    "framework": "XCTEST",
                    "uses_xcui_application": False,
                    "reasoning": "The non-UI test file uses XCTest.",
                    "evidence": "import XCTest; CheckoutTests: XCTestCase; XCTAssertEqual",
                }
            ],
            "additional_info": {
                "reasoning": "A non-UI test file uses XCTest.",
                "evidence": "import XCTest; CheckoutTests inherits XCTestCase and uses "
                "XCTAssertTrue and XCTAssertEqual, with no "
                "XCUIApplication.",
            },
        },
    ),
]

_METRICS = [
    (1, "isolation_shared_state", "shared_state", "Test Isolation", 1),
    (2, "test_logic", "logic", "Test Structure", 1),
    (2, "test_phases", "phases", "Test Structure", 0),
    (2, "test_assertions", "assertions", "Test Structure", 3),
    (2, "test_waiting", "waiting", "Test Structure", 0),
    (2, "test_suite_organization", "suite_organization", "Test Structure", 1),
    (
        2,
        "test_support_folder_placement",
        "support_folder_placement",
        "Test Structure",
        0,
    ),
    (3, "test_names", "test_names", "Test Naming", 3),
    (3, "suite_naming", "suite_naming", "Test Naming", 1),
    (4, "test_double_quality", "doubles", "Test Double Quality", 1),
    (5, "test_setup_structure", "setup", "Test Setup Complexity", 1),
    (6, "test_framework_usage", "framework", "Testing Framework", 1),
]

UNIT_TESTING_VALIDATION_SCENARIO = RuleValidationScenario(
    workflow_id="unit-testing",
    rule_path=PROJECT_ROOT / "references/testing/unit/swift/rule.md",
    fixture_path=PROJECT_ROOT
    / "testSupport/flow-engine/rules/unit-testing/fixtures/fixture-1.swift",
    analysis=[
        RuleAnalysisExpectation(step_id=step_id, output=output)
        for step_id, output in _ANALYSIS
    ],
    metrics=[
        RuleMetricExpectation(
            step_id=f"test_{number}.{step}",
            metric_id=f"TEST-{number}",
            observation_id=observation,
            detection_id=f"TEST-{number}",
            detection_name=name,
            value=value,
            severity="SEVERE" if value else "COMPLIANT",
            mcp_owned=True,
        )
        for number, step, observation, name, value in _METRICS
    ],
    final_severity="SEVERE",
    rule_scope=RuleScope.FILE,
    included_file_extensions=[".swift"],
    included_tags=["unit-test"],
    has_authored_exceptions=False,
    has_exception_step=False,
)
