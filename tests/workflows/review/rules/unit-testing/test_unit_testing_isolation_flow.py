from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[5] / "mcp-server"))

from testSupport.workflows.review.rules.unit_testing.unit_testing_flow_case import (
    UnitTestingFlowCase,
)

"""
solid-name: TestUnitTestingIsolationFlow
solid-category: integration-test
solid-spec: [SPEC-039, SPEC-055, SPEC-083]
solid-description: Verifies unit testing shared-state isolation scoring across test types and violation signals.
"""


class TestUnitTestingIsolationFlow(UnitTestingFlowCase):
    __test__ = True

    def test_test_type_does_not_exempt_isolation_scoring(self) -> None:
        tests = self.SCENARIO.analysis[0].output["tests"]
        for kind in ["UNIT", "INTEGRATION", "UI", "UNKNOWN"]:
            with self.subTest(kind=kind):
                for item in tests:
                    item["test_type"] = kind
                    item["is_performance_test"] = True
                result = self.harness.results.rule_result(
                    self.harness.runner.complete().run_id
                )
                self.assertEqual(result.metrics[0].value, 1)
                self.assertEqual(result.metrics[0].severity, "SEVERE")

    def test_shared_state_signals_at_one_location_count_once(self) -> None:
        state = self.SCENARIO.analysis[1].output["state"]
        state[0]["violations"].append("SINGLETON_ACCESS")
        state.append(dict(state[0]))
        result = self.harness.results.rule_result(self.harness.runner.complete().run_id)
        self.assertEqual(result.metrics[0].value, 1)

    def test_inspected_sources_without_violations_are_compliant(self) -> None:
        state = self.SCENARIO.analysis[1].output["state"]
        state[0]["violations"] = []
        result = self.harness.results.rule_result(self.harness.runner.complete().run_id)
        self.assertEqual(result.metrics[0].value, 0)
        self.assertEqual(result.metrics[0].severity, "COMPLIANT")
