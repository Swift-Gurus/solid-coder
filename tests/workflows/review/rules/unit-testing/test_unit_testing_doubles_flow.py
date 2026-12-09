from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[5] / "mcp-server"))

from testSupport.workflows.review.rules.unit_testing.unit_testing_flow_case import (
    UnitTestingFlowCase,
)

"""
solid-name: TestUnitTestingDoublesFlow
solid-category: unit-test
solid-spec: [SPEC-039, SPEC-055, SPEC-083]
solid-description: Verifies unit testing double, setup, and framework scoring.
"""


class TestUnitTestingDoublesFlow(UnitTestingFlowCase):
    __test__ = True

    def test_multiple_double_signals_and_duplicate_sites_count_once(self) -> None:
        doubles = self.SCENARIO.analysis[9].output["usages"]
        doubles[0]["misuses"].append("PARTIAL_SUT_MOCK")
        doubles.append(dict(doubles[0]))
        result = self.harness.results.rule_result(self.harness.runner.complete().run_id)
        self.assertEqual(result.metrics[9].value, 1)

    def test_compliant_double_does_not_hide_vacuous_assertions(self) -> None:
        self.SCENARIO.analysis[9].output["usages"][0]["misuses"] = []
        result = self.harness.results.rule_result(self.harness.runner.complete().run_id)
        metrics = {item.observation_id: item for item in result.metrics}
        self.assertEqual(
            (metrics["doubles"].value, metrics["doubles"].severity), (0, "COMPLIANT")
        )
        self.assertEqual(
            (metrics["assertions"].value, metrics["assertions"].severity), (3, "SEVERE")
        )

    def test_shared_setup_helper_is_not_repeated_inline_assembly(self) -> None:
        self.SCENARIO.analysis[10].output["patterns"][0]["issues"] = []
        result = self.harness.results.rule_result(self.harness.runner.complete().run_id)
        self.assertEqual(result.metrics[10].value, 0)
