"""Defines the backend-neutral live Unit Testing expectations."""

from __future__ import annotations

import json
import re
import sys
from dataclasses import replace
from pathlib import Path
from typing import ClassVar

_PROJECT_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(_PROJECT_ROOT / "mcp-server"))

from harness.review.review_result import ReviewResult
from preserved_live_workflow_run import PreservedLiveWorkflowRun
from review.prepare_review_input import PrepareReviewInput
from source.file_analysis_source import FileAnalysisSource
from workflows.support.rule_validation_e2e_live_base import RuleValidationE2ELiveBase

_FIXTURE = (
    _PROJECT_ROOT
    / "tests"
    / "testing"
    / "unit"
    / "swift"
    / "fixtures"
    / "fixture-1.swift"
)


"""
solid-name: UnitTestingValidationE2ELiveBase
solid-category: test-support
solid-spec: [SPEC-039, SPEC-055]
solid-description: Supplies Unit Testing fixtures, source-grounded isolation classifications, and locked MCP-scored observations to the shared live rule contract.
"""


class UnitTestingValidationE2ELiveBase(RuleValidationE2ELiveBase):
    WORKFLOW_ID = "unit-testing"
    ARTIFACT_SCENARIO = "unit-testing"
    FIXTURE = _FIXTURE
    EXPECTED_STEP_IDS: ClassVar[list[str]] = [
        "test_1.isolation_shared_state",
        "test_2.test_logic",
        "test_2.test_phases",
        "test_2.test_assertions",
        "test_2.test_waiting",
        "test_2.test_suite_organization",
        "test_2.test_support_folder_placement",
        "test_3.test_names",
        "test_3.suite_naming",
        "test_4.test_double_quality",
        "test_5.test_setup_structure",
        "test_6.test_framework_usage",
    ]
    EXPECTED_METRIC_IDS: ClassVar[list[str]] = [
        "TEST-1",
        "TEST-2",
        "TEST-2",
        "TEST-2",
        "TEST-2",
        "TEST-2",
        "TEST-2",
        "TEST-3",
        "TEST-3",
        "TEST-4",
        "TEST-5",
        "TEST-6",
    ]
    EXPECTED_OBSERVATION_IDS: ClassVar[list[str]] = [
        "shared_state",
        "logic",
        "phases",
        "assertions",
        "waiting",
        "suite_organization",
        "support_folder_placement",
        "test_names",
        "suite_naming",
        "doubles",
        "setup",
        "framework",
    ]
    EXPECTED_VALUES: ClassVar[list[int]] = [1, 1, 0, 3, 0, 1, 0, 3, 1, 1, 1, 1]
    EXPECTED_METRIC_SEVERITIES: ClassVar[list[str]] = [
        "SEVERE",
        "SEVERE",
        "COMPLIANT",
        "SEVERE",
        "COMPLIANT",
        "SEVERE",
        "COMPLIANT",
        "SEVERE",
        "SEVERE",
        "SEVERE",
        "SEVERE",
        "SEVERE",
    ]
    EXCEPTION_STEP_IDS: ClassVar[list[str]] = []
    EXPECTED_FINAL_SEVERITY = "SEVERE"
    ALLOW_AUXILIARY_STEPS = True
    EXPECTED_HAS_TEST_SUPPORT_LOGIC: ClassVar[bool] = True

    def test_static_state_is_classified_without_visible_use(self) -> None:
        self._assert_isolation_fixture(
            1,
            expected_sources={
                "CheckoutTests.sharedResult": (
                    "STATIC_OR_GLOBAL",
                    ("SHARED_MUTABLE_STATE", "TEST_PROPERTY_NOT_RESET"),
                )
            },
            state_evidence=("static var sharedResult",),
            value=1,
        )

    def test_reused_suite_classifies_reference_state_and_unreset_properties(
        self,
    ) -> None:
        self._assert_isolation_fixture(
            4,
            expected_sources={
                "LedgerTests.retainedSuites": (
                    "STATIC_OR_GLOBAL",
                    ("SHARED_MUTABLE_STATE", "TEST_PROPERTY_NOT_RESET"),
                ),
                "LedgerTests.balance": (
                    "TEST_INSTANCE_PROPERTY",
                    ("SHARED_MUTABLE_STATE", "TEST_PROPERTY_NOT_RESET"),
                ),
            },
            state_evidence=("retainedSuites", "balance"),
            value=2,
        )

    def test_production_singleton_is_classified(self) -> None:
        self._assert_isolation_fixture(
            5,
            expected_sources={"Registry.shared": ("SINGLETON", ("SINGLETON_ACCESS",))},
            state_evidence=("Registry.shared",),
            value=1,
        )

    def test_receipt_transfer_is_classified_as_shared_state(self) -> None:
        self._assert_isolation_fixture(
            6,
            expected_sources={
                "CheckoutTests.receipt": (
                    "STATIC_OR_GLOBAL",
                    ("SHARED_MUTABLE_STATE", "TEST_PROPERTY_NOT_RESET"),
                )
            },
            state_evidence=("receipt",),
            value=1,
        )

    def test_immutable_samples_and_reset_property_are_compliant(self) -> None:
        self._assert_isolation_fixture(
            7,
            state_evidence=("samples", "total"),
        )

    def test_fresh_suite_initialization_resets_instance_properties(self) -> None:
        self._assert_isolation_fixture(8, state_evidence=("total",))

    def test_shared_value_options_are_not_singletons(self) -> None:
        self._assert_isolation_fixture(
            9,
            state_evidence=("RequestOptions", "registry"),
        )

    def test_local_helper_and_failure_policy_do_not_share_state(self) -> None:
        self._assert_isolation_fixture(10, state_evidence=("LedgerFixture",))

    def test_stateless_test_has_a_compliant_evidenced_state_classification(
        self,
    ) -> None:
        self._assert_isolation_fixture(
            11,
            state_evidence=("greeting",),
        )

    def test_xctest_fresh_instances_do_not_require_explicit_setup(self) -> None:
        self._assert_isolation_fixture(12, state_evidence=("total",))

    def test_test_defined_singleton_is_classified(self) -> None:
        self._assert_isolation_fixture(
            13,
            expected_sources={
                "MockLedger.shared": ("SINGLETON", ("SINGLETON_ACCESS",))
            },
            state_evidence=("MockLedger.shared",),
            value=1,
        )

    def test_unit_integration_ui_and_performance_types_are_classified(self) -> None:
        self._assert_isolation_fixture(
            14,
            test_types={
                "testGreeting_whenReadingItsLength_returnsFive": ("UNIT", False),
                "testReceipt_whenWrittenToFile_canBeRead": ("INTEGRATION", False),
                "testCheckout_whenLaunched_showsCheckoutButton": ("UI", False),
                "testReceiptParsing_whenMeasured_returnsFortyTwo": ("UNIT", True),
            },
        )

    def test_instance_let_reference_is_recreated_for_each_test(self) -> None:
        self._assert_isolation_fixture(
            15,
            state_evidence=("ledger",),
        )

    def test_instance_let_value_containing_reference_is_recreated(self) -> None:
        self._assert_isolation_fixture(
            16,
            state_evidence=("context", "ledger"),
        )

    def _assert_isolation_fixture(
        self,
        number: int,
        *,
        expected_sources: dict[str, tuple[str, tuple[str, ...]]] | None = None,
        state_evidence: tuple[str, ...] = (),
        value: int = 0,
        empty_state: bool = False,
        test_types: dict[str, tuple[str, bool]] | None = None,
    ) -> None:
        fixtures = _PROJECT_ROOT / "tests/workflows/review/rules/unit-testing/fixtures"
        directory = fixtures / f"fixture-{number}"
        self.FIXTURE = (
            _FIXTURE
            if number == 1
            else (
                directory / f"fixture-{number}.swift"
                if directory.is_dir()
                else fixtures / f"fixture-{number}.swift"
            )
        )
        self.ARTIFACT_SCENARIO = f"unit-testing-fixture-{number}"
        primary_source = self.FIXTURE.read_text()
        source = primary_source
        self._source_project.review_target.write_text(source)
        context_sources = []
        context = ""
        for file in sorted(directory.rglob("*.swift")):
            if file == self.FIXTURE:
                continue
            relative = file.relative_to(directory)
            destination = self._source_project.root / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            text = file.read_text()
            destination.write_text(text)
            context_sources.append(FileAnalysisSource(path=destination))
            context += f"\n\nSource context: {relative}\n```swift\n{text}\n```"
            source += "\n" + text
        scenario = self.scenario
        run = self._run_scenario(
            replace(
                scenario,
                parameters=PrepareReviewInput(
                    target=FileAnalysisSource(path=self._source_project.review_target),
                    context_sources=context_sources,
                ),
                model_context=scenario.model_context + context,
            )
        )
        print(f"TEST-1 fixture-{number} classifications: {run.run_directory}")
        self._assert_codex_protocol(run)
        events = [
            json.loads(line)
            for line in (run.run_directory / "events.jsonl").read_text().splitlines()
        ]
        self.assertEqual(events[-1]["event"], "run_completed")
        self.assertFalse(
            {event.get("event") for event in events}
            & {"step_attempt_failed", "step_rejected", "run_failed"}
        )
        outputs = {
            event["local_step_id"]: event["outputs"]
            for event in events
            if event.get("event") == "step_completed" and event.get("local_step_id")
        }
        self.assertNotIn("test_1.classify_test_dependencies", outputs)
        assessment = outputs["test_1.classify_shared_test_state"]
        state = assessment["state"]
        self.assertEqual(len(state), len({item["location"] for item in state}))
        self.assertEqual(
            {
                item["location"]: (item["source_kind"], sorted(item["violations"]))
                for item in state
                if item["violations"]
            },
            {
                location: (kind, sorted(violations))
                for location, (kind, violations) in (expected_sources or {}).items()
            },
        )
        if empty_state:
            self.assertEqual(state, [])
        info = assessment["additional_info"]
        for item in [*state, info]:
            self.assertTrue(item["reasoning"].strip())
            self.assertTrue(item["evidence"].strip())
        evidence = "\n".join(item["evidence"] for item in [*state, info])
        for fragment in state_evidence:
            self.assertIn("".join(fragment.split()), "".join(source.split()))
            self.assertIn(
                "".join(fragment.split()),
                "".join(evidence.replace("`", "").split()),
            )
        self._assert_test_types(
            outputs["test_1.classify_test_type"]["tests"], primary_source, test_types
        )
        result = ReviewResult.model_validate_json(
            (run.run_directory / "results/review/result.json").read_text()
        )
        rule = next(
            item for item in result.rule_results if item.workflow_id == "unit-testing"
        )
        metrics = [item for item in rule.metrics if item.metric_id == "TEST-1"]
        self.assertEqual(len(metrics), 1)
        metric = metrics[0]
        self.assertEqual(metric.observation_id, "shared_state")
        self.assertEqual(metric.value, value)
        self.assertEqual(metric.severity, "SEVERE" if value else "COMPLIANT")
        records = [item for item in state if item["violations"]] or state
        expected = (
            {
                field: "\n".join(
                    f"{item['location']}: {item[field]}" for item in records
                )
                for field in ("reasoning", "evidence")
            }
            if records
            else info
        )
        self.assertEqual(metric.additional_info.reasoning, expected["reasoning"])
        self.assertEqual(metric.additional_info.evidence, expected["evidence"])
        self.assertIsNotNone(metric.derivation)

    def _assert_test_types(
        self,
        classifications: list[dict],
        source: str,
        expected: dict[str, tuple[str, bool]] | None,
    ) -> None:
        declarations = [
            (match.group(1), source.count("\n", 0, match.start()) + 1)
            for match in re.finditer(r"\bfunc\s+(test\w+)\s*\(", source)
        ]
        expected = (
            expected
            if expected is not None
            else {name: ("UNIT", False) for name, _ in declarations}
        )
        actual = {}
        for item in classifications:
            self.assertTrue(item["reasoning"].strip())
            self.assertTrue(item["evidence"].strip())
            names = [name for name in expected if name in item["location"]]
            if not names:
                line = re.search(r"(?::|line\s+)(\d+)", item["location"])
                if line:
                    number = int(line.group(1))
                    names = [
                        name
                        for index, (name, start) in enumerate(declarations)
                        if start - 1 <= number
                        and (
                            index + 1 == len(declarations)
                            or number < declarations[index + 1][1] - 1
                        )
                    ]
            if not names:
                names = [name for name in expected if name in item["evidence"]]
            self.assertEqual(len(names), 1, f"Ambiguous test classification: {item}")
            name = names[0]
            self.assertNotIn(name, actual)
            actual[name] = (item["test_type"], item["is_performance_test"])
        self.assertEqual(actual, expected)

    def assert_workflow(self, run: PreservedLiveWorkflowRun) -> None:
        super().assert_workflow(run)
        events = [
            json.loads(line)
            for line in (run.run_directory / "events.jsonl").read_text().splitlines()
        ]
        state = next(
            event["outputs"]["state"]
            for event in events
            if event.get("event") == "step_completed"
            and event.get("local_step_id") == "test_1.classify_shared_test_state"
        )
        findings = [item for item in state if item["violations"]]
        self.assertEqual(
            [
                (
                    item["location"],
                    item["source_kind"],
                    sorted(item["violations"]),
                )
                for item in findings
            ],
            [
                (
                    "CheckoutTests.sharedResult",
                    "STATIC_OR_GLOBAL",
                    ["SHARED_MUTABLE_STATE", "TEST_PROPERTY_NOT_RESET"],
                )
            ],
        )
        self.assertIn(
            "staticvarsharedResult",
            "".join(findings[0]["evidence"].replace("`", "").split()),
        )
        organization = next(
            event["outputs"]
            for event in events
            if event.get("event") == "step_completed"
            and event.get("local_step_id") == "test_2.classify_test_organization"
        )
        file = organization["files"][0]
        self.assertFalse(file["has_multiple_suites"])
        self.assertFalse(file["has_suite_mixing_units"])
        self.assertEqual(
            file["has_test_support_logic"], self.EXPECTED_HAS_TEST_SUPPORT_LOGIC
        )
        self.assertEqual(len(organization["supporting_declarations"]), 1)
        support = organization["supporting_declarations"][0]
        self.assertEqual(
            support["is_mixed_with_tests"], self.EXPECTED_HAS_TEST_SUPPORT_LOGIC
        )
        if not self.EXPECTED_HAS_TEST_SUPPORT_LOGIC:
            self.assertEqual(support["folder_placement"], "DEDICATED")
            self.assertEqual(organization["folder_verification"]["status"], "VERIFIED")
        doubles = next(
            event["outputs"]
            for event in events
            if event.get("event") == "step_completed"
            and event.get("local_step_id") == "test_4.classify_test_double_misuse"
        )
        self.assertEqual(len(doubles["usages"]), 1)
        self.assertEqual(doubles["usages"][0]["misuses"], ["UNNECESSARY_DOUBLE"])

    def test_separate_support_clears_placement_but_keeps_unnecessary_double_finding(
        self,
    ) -> None:
        fixtures = (
            _PROJECT_ROOT
            / "tests/workflows/review/rules/unit-testing/fixtures/fixture-3"
        )
        self.FIXTURE = fixtures / "fixture-3.swift"
        self.ARTIFACT_SCENARIO = "unit-testing-external-support"
        self.EXPECTED_HAS_TEST_SUPPORT_LOGIC = False
        self.EXPECTED_VALUES = list(self.EXPECTED_VALUES)
        self.EXPECTED_METRIC_SEVERITIES = list(self.EXPECTED_METRIC_SEVERITIES)
        index = self.EXPECTED_OBSERVATION_IDS.index("suite_organization")
        self.EXPECTED_VALUES[index] = 0
        self.EXPECTED_METRIC_SEVERITIES[index] = "COMPLIANT"
        self._source_project.review_target.write_text(self.FIXTURE.read_text())
        support = self._source_project.root / "Tests/Support/MockPriceFormatter.swift"
        support.parent.mkdir(parents=True)
        support_source = (fixtures / "Support/MockPriceFormatter.swift").read_text()
        support.write_text(support_source)
        scenario = self.scenario
        scenario = replace(
            scenario,
            parameters=PrepareReviewInput(
                target=FileAnalysisSource(path=self._source_project.review_target),
                context_sources=[FileAnalysisSource(path=support)],
            ),
            model_context=(
                scenario.model_context
                + "\n\nSupporting source file: Tests/Support/MockPriceFormatter.swift\n"
                + f"```swift\n{support_source}\n```"
            ),
        )
        run = self._run_scenario(scenario)
        self.assert_workflow(run)

    def test_consistent_names_have_no_naming_findings(self) -> None:
        self.FIXTURE = (
            _PROJECT_ROOT
            / "tests/workflows/review/rules/unit-testing/fixtures/fixture-2.swift"
        )
        self.ARTIFACT_SCENARIO = "unit-testing-consistent-naming"
        self._source_project.review_target.write_text(self.FIXTURE.read_text())
        run = self._run_scenario(self.scenario)
        self._assert_codex_protocol(run)
        result = ReviewResult.model_validate_json(
            (run.run_directory / "results/review/result.json").read_text()
        )
        rule = next(
            item for item in result.rule_results if item.workflow_id == "unit-testing"
        )
        metrics = {
            item.observation_id: item
            for item in rule.metrics
            if item.metric_id == "TEST-3"
        }
        self.assertEqual(set(metrics), {"test_names", "suite_naming"})
        events = [
            json.loads(line)
            for line in (run.run_directory / "events.jsonl").read_text().splitlines()
        ]
        for classifier, observation, collection in [
            ("classify_test_names", "test_names", "names"),
            ("classify_suite_naming", "suite_naming", "suites"),
        ]:
            with self.subTest(observation=observation):
                metric = metrics[observation]
                self.assertEqual((metric.value, metric.severity), (0, "COMPLIANT"))
                assessment = next(
                    event["outputs"]
                    for event in events
                    if event.get("event") == "step_completed"
                    and event.get("local_step_id") == f"test_3.{classifier}"
                )
                self.assertTrue(assessment[collection])
                for record in assessment[collection]:
                    if collection == "names":
                        self.assertEqual(record["issues"], [])
                    else:
                        self.assertFalse(record["has_inconsistent_pattern"])
                    self.assertTrue(record["reasoning"].strip())
                    self.assertTrue(record["evidence"].strip())
                self.assertEqual(
                    metric.additional_info.reasoning,
                    "\n".join(
                        f"{record['location']}: {record['reasoning']}"
                        for record in assessment[collection]
                    ),
                )
                self.assertEqual(
                    metric.additional_info.evidence,
                    "\n".join(
                        f"{record['location']}: {record['evidence']}"
                        for record in assessment[collection]
                    ),
                )
                self.assertIsNotNone(metric.derivation)
