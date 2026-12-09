from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[5] / "mcp-server"))

from testSupport.workflows.review.rules.structured_concurrency.structured_concurrency_flow_case import (
    StructuredConcurrencyFlowCase,
)

"""
solid-name: TestStructuredConcurrencyAwaitFlow
solid-category: integration-test
solid-spec: [SPEC-039, SPEC-055, SPEC-083]
solid-description: Verifies structured concurrency sequential await and duration scoring including dependency, ordering, and duplicate observations.
"""


class TestStructuredConcurrencyAwaitFlow(StructuredConcurrencyFlowCase):
    __test__ = True

    def test_await_dependency_ordering_and_shared_effects_are_not_independent(
        self,
    ) -> None:
        awaits = self.SCENARIO.analysis[3].output["awaits"]
        awaits[0]["has_data_dependency"] = True
        awaits[1]["requires_ordering"] = True
        awaits[2]["has_conflicting_effects"] = True

        completed = self.harness.runner.complete()

        self.assertEqual(
            self.harness.results.rule_result(completed.run_id).metrics[3].value, 0
        )

    def test_duplicate_await_observations_do_not_increase_the_measurement(self) -> None:
        awaits = self.SCENARIO.analysis[3].output["awaits"]
        awaits.append(
            {**awaits[0], "reasoning": "The same occurrence was described again."}
        )

        completed = self.harness.runner.complete()

        self.assertEqual(
            self.harness.results.rule_result(completed.run_id).metrics[3].value, 3
        )

    def test_typed_duration_is_not_raw_and_nanosecond_sleep_counts_once(self) -> None:
        durations = self.SCENARIO.analysis[5].output["durations"]
        durations.append(
            {
                **durations[0],
                "uses_nanosecond_sleep": False,
                "is_raw_integer_duration": False,
                "location": "typed sleep",
                "evidence": "Task.sleep(for: .seconds(2))",
            }
        )

        completed = self.harness.runner.complete()

        self.assertEqual(
            self.harness.results.rule_result(completed.run_id).metrics[5].value, 1
        )
