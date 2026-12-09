from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[5] / "mcp-server"))

from testSupport.workflows.review.rules.unit_testing.unit_testing_flow_case import (
    UnitTestingFlowCase,
)

"""
solid-name: TestUnitTestingLogicFlow
solid-category: integration-test
solid-spec: [SPEC-039, SPEC-055, SPEC-083]
solid-description: Verifies unit testing logic and phase scoring including scoped allowances for performance measurement and parameterization.
"""


class TestUnitTestingLogicFlow(UnitTestingFlowCase):
    __test__ = True

    def test_performance_allowance_does_not_exempt_manual_error_handling(self) -> None:
        logic = self.SCENARIO.analysis[2].output["logic"]
        logic[0]["purpose"] = "PERFORMANCE_MEASUREMENT"
        logic.append(
            {**logic[0], "location": "manual catch", "kind": "MANUAL_ERROR_HANDLING"}
        )
        result = self.harness.results.rule_result(self.harness.runner.complete().run_id)
        self.assertEqual(result.metrics[1].value, 1)
        self.assertEqual(result.metrics[3].value, 3)

    def test_parameterized_loop_allowance_does_not_exempt_conditionals(self) -> None:
        logic = self.SCENARIO.analysis[2].output["logic"]
        logic[0]["purpose"] = "PARAMETERIZATION"
        logic.append({**logic[0], "location": "data loop", "kind": "LOOP"})
        result = self.harness.results.rule_result(self.harness.runner.complete().run_id)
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
                result = self.harness.results.rule_result(
                    self.harness.runner.complete().run_id
                )
                self.assertEqual(result.metrics[2].value, expected)
