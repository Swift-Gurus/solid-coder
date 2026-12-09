from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[5] / "mcp-server"))

from testSupport.workflows.review.rules.unit_testing.unit_testing_flow_case import (
    UnitTestingFlowCase,
)

"""
solid-name: TestUnitTestingOrganizationFlow
solid-category: integration-test
solid-spec: [SPEC-039, SPEC-055, SPEC-083]
solid-description: Verifies unit testing suite organization and support folder placement scoring, including unavailable placement when the folder cannot be verified.
"""


class TestUnitTestingOrganizationFlow(UnitTestingFlowCase):
    __test__ = True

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
        result = self.harness.results.rule_result(self.harness.runner.complete().run_id)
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
        result = self.harness.results.rule_result(self.harness.runner.complete().run_id)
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
                result = self.harness.results.rule_result(
                    self.harness.runner.complete().run_id
                )
                metrics = {metric.observation_id: metric for metric in result.metrics}
                self.assertEqual(metrics["suite_organization"].value, 0)
                self.assertEqual(metrics["support_folder_placement"].value, expected)
