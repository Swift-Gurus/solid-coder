from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[5] / "mcp-server"))

from testSupport.workflows.review.rules.unit_testing.unit_testing_flow_case import (
    UnitTestingFlowCase,
)
from testSupport.workflows.review.rules.unit_testing.unit_testing_state_context_assertions import (
    UnitTestingStateContextAssertions,
)

"""
solid-name: TestUnitTestingIncludedFlow
solid-category: integration-test
solid-spec: [SPEC-039, SPEC-055, SPEC-083]
solid-description: Verifies that the unit testing rule included in a parent workflow publishes one complete audited result.
"""


class TestUnitTestingIncludedFlow(UnitTestingFlowCase):
    __test__ = True

    def test_included_split_rule_publishes_one_complete_audited_result(self) -> None:
        workflow = self.harness.project_root / "workflow.yaml"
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
        started = self.harness.orchestrator.flow_start(
            str(workflow),
            {
                "review_unit": {"target": {"name": self.harness.fixture.name}},
            },
        )
        self.assertIsNone(started.error, started.error)
        self.assertEqual(len(started.steps), 11)
        completed = UnitTestingStateContextAssertions(
            self, self.SCENARIO, self.harness.orchestrator
        ).assert_available_after_test_types(started)
        while completed.steps:
            completed = self.harness.orchestrator.flow_next(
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
        results = self.harness.results.aggregate_result(started.run_id).rule_results
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].workflow_id, "unit-testing")
        self.assertEqual(
            [metric.value for metric in results[0].metrics],
            [metric.value for metric in self.SCENARIO.metrics],
        )
        self.assertTrue(
            all(metric.derivation is not None for metric in results[0].metrics)
        )
