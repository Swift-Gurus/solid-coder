from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[5] / "mcp-server"))

from testSupport.workflows.review.rules.unit_testing.unit_testing_flow_case import (
    UnitTestingFlowCase,
)

"""
solid-name: TestUnitTestingNamingFlow
solid-category: integration-test
solid-spec: [SPEC-039, SPEC-055, SPEC-083]
solid-description: Verifies individual test name and suite naming consistency scoring for the unit testing rule.
"""


class TestUnitTestingNamingFlow(UnitTestingFlowCase):
    __test__ = True

    def _naming_metrics(self):
        result = self.harness.results.rule_result(self.harness.runner.complete().run_id)
        return {
            item.observation_id: item
            for item in result.metrics
            if item.metric_id == "TEST-3"
        }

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
                metrics = self._naming_metrics()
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
        metrics = self._naming_metrics()
        self.assertEqual(
            (metrics["test_names"].value, metrics["test_names"].severity),
            (0, "COMPLIANT"),
        )
        self.assertEqual(
            (metrics["suite_naming"].value, metrics["suite_naming"].severity),
            (1, "SEVERE"),
        )

    def test_aligned_names_have_no_individual_or_suite_naming_findings(self) -> None:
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
        metrics = list(self._naming_metrics().values())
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
