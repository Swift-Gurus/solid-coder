"""
solid-name: test_unit_testing_validation_flow
solid-category: integration-test
solid-spec: [SPEC-039, SPEC-055]
solid-description: Verifies split classifications, scoped exclusions, naming thresholds, organization, evidence validation, and audited scoring.
"""

from __future__ import annotations

import sys
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(_PROJECT_ROOT / "mcp-server"))

from harness.flow.flow_next_result import FlowNextResult
from harness.flow.flow_start_result import FlowStartResult
from harness.rule.rule_scope import RuleScope

from testSupport.workflows.review.expectations.rule_analysis_expectation import (
    RuleAnalysisExpectation,
)
from testSupport.workflows.review.expectations.rule_metric_expectation import (
    RuleMetricExpectation,
)
from testSupport.workflows.review.validation.rule_validation_flow_contract import (
    RuleValidationFlowContract,
)
from testSupport.workflows.review.validation.rule_validation_scenario import (
    RuleValidationScenario,
)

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


class TestUnitTestingValidationFlow(RuleValidationFlowContract):
    __test__ = True
    PROJECT_ROOT = _PROJECT_ROOT
    SCENARIO = RuleValidationScenario(
        workflow_id="unit-testing",
        rule_path=_PROJECT_ROOT / "references/testing/unit/swift/rule.md",
        fixture_path=Path(__file__).resolve().parents[5]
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
    )

    def setUp(self) -> None:
        self.SCENARIO = self.SCENARIO.model_copy(deep=True)
        super().setUp()

    def test_exposes_only_model_owned_steps_and_one_exception(self) -> None:
        checkpoint = self._complete_workflow()
        self.assertEqual(
            set(checkpoint.step_ids),
            {analysis.step_id for analysis in self.SCENARIO.analysis},
        )
        self.assertNotIn(self.review_unit, "\n".join(checkpoint.prompts))

    def test_uses_canonical_rule_detection_and_exception_instructions(self) -> None:
        prompts = "\n".join(self._complete_workflow().prompts)
        for phrase in [
            "source_kind",
            "SHARED_MUTABLE_STATE",
            "SINGLETON_ACCESS",
            "production or test-defined singleton",
            "Fresh suite",
            "One record per distinct state source",
            "is_performance_test",
            "PARAMETERIZATION",
            "PHASE_COMMENTS",
            "DECOMPOSED_MODEL",
            "waits_for_async_completion",
            "has_suite_mixing_units",
            "has_test_support_logic",
            "dedicated support folders",
            "MISSING_SCENARIO",
            "PARTIAL_SUT_MOCK",
            "REPEATED_INLINE_SETUP",
            "COMPLEX_INLINE_SETUP",
            "REPEATED_TEST_FLOW",
            "XCUIApplication",
        ]:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, prompts)
        self.assertNotIn("SEVERE", prompts)

    def test_exception_makes_metric_decisions_compliant_without_hiding_evidence(
        self,
    ) -> None:
        result = self._rule_result(self._complete_workflow(is_exception=True).run_id)
        self.assertFalse(result.exception.is_exception)
        self.assertEqual(result.severity, "SEVERE")

    def test_test_type_is_available_before_state_classification(self) -> None:
        started = self._start()
        self.assertNotIn(
            "test_1.classify_shared_test_state",
            {step.step_id for step in started.steps},
        )
        self._verify_state_classification_context(started)

    def _verify_state_classification_context(
        self, started: FlowStartResult
    ) -> FlowNextResult:
        step = next(
            step
            for step in started.steps
            if step.step_id.endswith("test_1.classify_test_type")
        )
        current = self.sut.flow_next(
            {step.instance_id: self.SCENARIO.analysis[0].output}
        )
        state = next(
            step
            for step in current.steps
            if step.step_id.endswith("test_1.classify_shared_test_state")
        )
        self.assertIn("CheckoutTests.test1", state.prompt)
        self.assertIn("UNIT", state.prompt)
        self.assertIn("CheckoutTests.test1", state.authored_step.context or "")
        self.assertIn("UNIT", state.authored_step.context or "")
        return current

    def test_test_type_does_not_exempt_isolation_scoring(self) -> None:
        tests = self.SCENARIO.analysis[0].output["tests"]
        for kind in ["UNIT", "INTEGRATION", "UI", "UNKNOWN"]:
            with self.subTest(kind=kind):
                for item in tests:
                    item["test_type"] = kind
                    item["is_performance_test"] = True
                result = self._rule_result(self._complete_workflow().run_id)
                self.assertEqual(result.metrics[0].value, 1)
                self.assertEqual(result.metrics[0].severity, "SEVERE")

    def test_shared_state_signals_at_one_location_count_once(self) -> None:
        state = self.SCENARIO.analysis[1].output["state"]
        state[0]["violations"].append("SINGLETON_ACCESS")
        state.append(dict(state[0]))
        result = self._rule_result(self._complete_workflow().run_id)
        self.assertEqual(result.metrics[0].value, 1)

    def test_inspected_sources_without_violations_are_compliant(self) -> None:
        state = self.SCENARIO.analysis[1].output["state"]
        state[0]["violations"] = []
        result = self._rule_result(self._complete_workflow().run_id)
        self.assertEqual(result.metrics[0].value, 0)
        self.assertEqual(result.metrics[0].severity, "COMPLIANT")

    def test_performance_allowance_does_not_exempt_manual_error_handling(self) -> None:
        logic = self.SCENARIO.analysis[2].output["logic"]
        logic[0]["purpose"] = "PERFORMANCE_MEASUREMENT"
        logic.append(
            {**logic[0], "location": "manual catch", "kind": "MANUAL_ERROR_HANDLING"}
        )
        result = self._rule_result(self._complete_workflow().run_id)
        self.assertEqual(result.metrics[1].value, 1)
        self.assertEqual(result.metrics[3].value, 3)

    def test_parameterized_loop_allowance_does_not_exempt_conditionals(self) -> None:
        logic = self.SCENARIO.analysis[2].output["logic"]
        logic[0]["purpose"] = "PARAMETERIZATION"
        logic.append({**logic[0], "location": "data loop", "kind": "LOOP"})
        result = self._rule_result(self._complete_workflow().run_id)
        self.assertEqual(result.metrics[1].value, 1)

    def test_measurement_phase_allowance_keeps_unrelated_behavior_and_comments(
        self,
    ) -> None:
        phases = self.SCENARIO.analysis[3].output["phases"]
        phases[0]["purpose"] = "PERFORMANCE_MEASUREMENT"
        for issues, expected in [
            (["INTERLEAVED_PHASES"], 0),
            (["INTERLEAVED_PHASES", "PHASE_COMMENTS"], 1),
            (["UNRELATED_BEHAVIORS"], 1),
        ]:
            with self.subTest(issues=issues):
                phases[0]["issues"] = issues
                result = self._rule_result(self._complete_workflow().run_id)
                self.assertEqual(result.metrics[2].value, expected)

    def test_unverified_folder_is_unavailable_without_hiding_support_logic(
        self,
    ) -> None:
        organization = self.SCENARIO.analysis[6].output
        organization["folder_verification"]["status"] = "UNABLE_TO_VERIFY"
        organization["supporting_declarations"].append(
            {
                **organization["supporting_declarations"][0],
                "location": "ExternalFixture",
                "is_mixed_with_tests": False,
                "folder_placement": "UNKNOWN",
                "reasoning": "The external fixture definition and path are unavailable.",
                "evidence": "The test references ExternalFixture without supplying its declaration.",
            }
        )
        result = self._rule_result(self._complete_workflow().run_id)
        self.assertEqual(
            [metric.observation_id for metric in result.unavailable_metrics],
            ["support_folder_placement"],
        )
        self.assertEqual(
            next(
                metric.value
                for metric in result.metrics
                if metric.observation_id == "suite_organization"
            ),
            1,
        )

    def test_colocated_support_is_counted_once_through_the_file_flag(self) -> None:
        organization = self.SCENARIO.analysis[6].output
        self.assertFalse(organization["files"][0]["has_suite_mixing_units"])
        self.assertTrue(organization["files"][0]["has_test_support_logic"])
        organization["supporting_declarations"].append(
            dict(organization["supporting_declarations"][0])
        )
        result = self._rule_result(self._complete_workflow().run_id)
        metrics = {metric.observation_id: metric for metric in result.metrics}
        self.assertEqual(metrics["suite_organization"].value, 1)
        self.assertEqual(metrics["support_folder_placement"].value, 0)
        self.assertNotIn("support_mixing", metrics)
        self.assertEqual(metrics["doubles"].value, 1)

    def test_external_support_placement_is_independent_of_the_file_flag(self) -> None:
        organization = self.SCENARIO.analysis[6].output
        organization["files"][0].update(
            has_test_support_logic=False,
            reasoning="The test file uses a mock declared in a separate file.",
            evidence="CheckoutTests creates MockPriceFormatter; its declaration is external.",
        )
        support = organization["supporting_declarations"][0]
        support.update(
            location="Tests/Utilities/MockPriceFormatter.swift",
            is_mixed_with_tests=False,
            reasoning="The supporting mock is defined outside the test-suite file.",
            evidence="Tests/Utilities/MockPriceFormatter.swift declares MockPriceFormatter.",
        )
        for placement, expected in [("OTHER", 1), ("DEDICATED", 0)]:
            with self.subTest(placement=placement):
                support["folder_placement"] = placement
                result = self._rule_result(self._complete_workflow().run_id)
                metrics = {metric.observation_id: metric for metric in result.metrics}
                self.assertEqual(metrics["suite_organization"].value, 0)
                self.assertEqual(metrics["support_folder_placement"].value, expected)

    def test_organization_requires_the_test_support_logic_classification(self) -> None:
        started = self._start()
        output = self.SCENARIO.analysis[6].output
        del output["files"][0]["has_test_support_logic"]
        step = next(
            item
            for item in started.steps
            if item.step_id == "test_2.classify_test_organization"
        )
        rejected = self.sut.flow_next({step.instance_id: output})
        retry = next(item for item in rejected.steps if item.step_id == step.step_id)
        self.assertIn("has_test_support_logic", retry.rejection_reason)

    def test_each_poorly_named_test_is_severe_and_counts_once(self) -> None:
        original = self.SCENARIO.analysis[7].output["names"]
        self.SCENARIO.analysis[8].output["suites"][0]["has_inconsistent_pattern"] = (
            False
        )
        for count, severity in [
            (0, "COMPLIANT"),
            (1, "SEVERE"),
            (2, "SEVERE"),
            (3, "SEVERE"),
        ]:
            with self.subTest(count=count):
                self.SCENARIO.analysis[7].output["names"] = original[:count]
                result = self._rule_result(self._complete_workflow().run_id)
                metrics = {
                    item.observation_id: item
                    for item in result.metrics
                    if item.metric_id == "TEST-3"
                }
                self.assertEqual(
                    (metrics["test_names"].value, metrics["test_names"].severity),
                    (count, severity),
                )
                self.assertEqual(
                    (metrics["suite_naming"].value, metrics["suite_naming"].severity),
                    (0, "COMPLIANT"),
                )

    def test_one_inconsistent_suite_is_severe_with_compliant_test_names(self) -> None:
        for name in self.SCENARIO.analysis[7].output["names"]:
            name["issues"] = []
        result = self._rule_result(self._complete_workflow().run_id)
        metrics = {
            item.observation_id: item
            for item in result.metrics
            if item.metric_id == "TEST-3"
        }
        self.assertEqual(
            (metrics["test_names"].value, metrics["test_names"].severity),
            (0, "COMPLIANT"),
        )
        self.assertEqual(
            (metrics["suite_naming"].value, metrics["suite_naming"].severity),
            (1, "SEVERE"),
        )

    def test_multiple_double_signals_and_duplicate_sites_count_once(self) -> None:
        doubles = self.SCENARIO.analysis[9].output["usages"]
        doubles[0]["misuses"].append("PARTIAL_SUT_MOCK")
        doubles.append(dict(doubles[0]))
        result = self._rule_result(self._complete_workflow().run_id)
        self.assertEqual(result.metrics[9].value, 1)

    def test_compliant_double_does_not_hide_vacuous_assertions(self) -> None:
        self.SCENARIO.analysis[9].output["usages"][0]["misuses"] = []
        result = self._rule_result(self._complete_workflow().run_id)
        metrics = {item.observation_id: item for item in result.metrics}
        self.assertEqual(
            (metrics["doubles"].value, metrics["doubles"].severity), (0, "COMPLIANT")
        )
        self.assertEqual(
            (metrics["assertions"].value, metrics["assertions"].severity), (3, "SEVERE")
        )

    def test_shared_setup_helper_is_not_repeated_inline_assembly(self) -> None:
        self.SCENARIO.analysis[10].output["patterns"][0]["issues"] = []
        result = self._rule_result(self._complete_workflow().run_id)
        self.assertEqual(result.metrics[10].value, 0)

    def test_ui_framework_allowance_does_not_exempt_other_metrics(self) -> None:
        self.SCENARIO.analysis[11].output["frameworks"][0]["uses_xcui_application"] = (
            True
        )
        result = self._rule_result(self._complete_workflow().run_id)
        self.assertEqual(result.metrics[11].value, 0)
        self.assertEqual(result.metrics[0].value, 1)
        self.assertEqual(result.severity, "SEVERE")

    def test_rejects_classification_without_evidence(self) -> None:
        started = self._start()
        type_step = next(
            step
            for step in started.steps
            if step.step_id == "test_1.classify_test_type"
        )
        current = self.sut.flow_next(
            {type_step.instance_id: self.SCENARIO.analysis[0].output}
        )
        output = self.SCENARIO.analysis[1].output
        del output["state"][0]["evidence"]
        step = next(
            item
            for item in current.steps
            if item.step_id == "test_1.classify_shared_test_state"
        )
        rejected = self.sut.flow_next({step.instance_id: output})
        self.assertEqual(rejected.status, "ready")
        retry = next(item for item in rejected.steps if item.step_id == step.step_id)
        self.assertIn("evidence", retry.rejection_reason)

    def test_included_split_rule_publishes_one_complete_audited_result(self) -> None:
        workflow = self.project_root / "workflow.yaml"
        workflow.write_text(
            "id: included-unit-testing\n"
            "name: Included Unit Testing\n"
            "max_turns: 32\n"
            "steps:\n"
            "  - include: {workflow: unit-testing}\n"
            "    as: review\n"
            "    with:\n"
            "      review_unit: '{{params.review_unit}}'\n"
        )
        started = self.sut.flow_start(
            str(workflow),
            {
                "review_unit": {"target": {"name": self.review_unit_name}},
            },
        )
        self.assertIsNone(started.error, started.error)
        self.assertEqual(len(started.steps), 11)
        completed = self._verify_state_classification_context(started)
        while completed.steps:
            completed = self.sut.flow_next(
                {
                    step.instance_id: next(
                        analysis.output
                        for analysis in self.SCENARIO.analysis
                        if step.step_id.endswith(analysis.step_id)
                    )
                    for step in completed.steps
                }
            )
        self.assertEqual(completed.status, "done", completed.error)
        results = self._aggregate_result(started.run_id).rule_results
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].workflow_id, "unit-testing")
        self.assertEqual(
            [metric.value for metric in results[0].metrics],
            [metric.value for metric in self.SCENARIO.metrics],
        )
        self.assertTrue(
            all(metric.derivation is not None for metric in results[0].metrics)
        )

    def test_preserves_record_assessments_and_empty_collection_summaries(
        self,
    ) -> None:
        result = self._rule_result(self._complete_workflow().run_id)
        outputs = {
            analysis.step_id: analysis.output for analysis in self.SCENARIO.analysis
        }
        for metric in result.metrics:
            with self.subTest(observation=metric.observation_id):
                source = outputs[metric.derivation.source.step_id]
                records = source[metric.derivation.source.output_name]
                selected = [
                    records[index] for index in metric.derivation.matched_indexes
                ] or records
                expected = (
                    {
                        field: "\n".join(
                            f"{record['location']}: {record[field]}"
                            for record in selected
                        )
                        for field in ("reasoning", "evidence")
                    }
                    if records
                    else source["additional_info"]
                )
                self.assertEqual(
                    metric.additional_info.reasoning, expected["reasoning"]
                )
                self.assertEqual(metric.additional_info.evidence, expected["evidence"])
                self.assertNotIn("matched indexes", metric.additional_info.evidence)
        phases = next(
            metric for metric in result.metrics if metric.observation_id == "phases"
        )
        self.assertEqual(phases.derivation.source_size, 3)
        self.assertEqual(phases.derivation.matched_indexes, [])
        waiting = next(
            metric for metric in result.metrics if metric.observation_id == "waiting"
        )
        self.assertEqual(waiting.derivation.source_size, 0)
        self.assertEqual(waiting.derivation.matched_indexes, [])
        logic = next(
            metric for metric in result.metrics if metric.observation_id == "logic"
        )
        self.assertEqual(logic.derivation.matched_indexes, [0])
        self.assertEqual(logic.derivation.distinct_indexes, [0])

    def test_empty_collection_requires_an_evidenced_model_assessment(self) -> None:
        started = self._start()
        step = next(
            item
            for item in started.steps
            if item.step_id == "test_2.classify_test_phases"
        )
        rejected = self.sut.flow_next({step.instance_id: {"phases": []}})
        retry = next(item for item in rejected.steps if item.step_id == step.step_id)
        self.assertIn("additional_info", retry.rejection_reason)
        rejected = self.sut.flow_next(
            {
                retry.instance_id: {
                    "phases": [],
                    "additional_info": {
                        "reasoning": "Reviewed phases.",
                        "evidence": "",
                    },
                }
            }
        )
        retry = next(item for item in rejected.steps if item.step_id == step.step_id)
        self.assertIn("evidence", retry.rejection_reason)

    def test_aligned_names_have_no_individual_or_suite_naming_findings(self) -> None:
        self.review_unit = (
            Path(__file__).resolve().parents[5]
            / "testSupport/flow-engine/rules/unit-testing/fixtures/fixture-2.swift"
        ).read_text()
        names = [
            "testCheckout_whenAllowed_returnsTrue",
            "testTotal_whenInitialized_returnsTen",
            "testFormatting_whenConfigured_returnsConfiguredPrice",
        ]
        output = self.SCENARIO.analysis[7].output
        output["names"] = [
            {
                "location": f"CheckoutTests.{name}",
                "issues": [],
                "reasoning": "The name describes behavior, condition, and expected outcome.",
                "evidence": f"func {name}()",
            }
            for name in names
        ]
        suite_output = self.SCENARIO.analysis[8].output
        suite_output["suites"] = [
            {
                "location": "CheckoutTests",
                "has_inconsistent_pattern": False,
                "reasoning": "All names use the same behavior, condition, outcome pattern.",
                "evidence": ", ".join(names),
            }
        ]
        for assessment in (output, suite_output):
            assessment["additional_info"] = {
                "reasoning": "All three tests have descriptive names and a consistent suite convention.",
                "evidence": ", ".join(names),
            }
        result = self._rule_result(self._complete_workflow().run_id)
        metrics = [item for item in result.metrics if item.metric_id == "TEST-3"]
        self.assertEqual(
            [metric.observation_id for metric in metrics],
            ["test_names", "suite_naming"],
        )
        for metric in metrics:
            with self.subTest(observation=metric.observation_id):
                self.assertEqual((metric.value, metric.severity), (0, "COMPLIANT"))
                records = (
                    output["names"]
                    if metric.observation_id == "test_names"
                    else suite_output["suites"]
                )
                self.assertEqual(
                    metric.additional_info.evidence,
                    "\n".join(
                        f"{record['location']}: {record['evidence']}"
                        for record in records
                    ),
                )
