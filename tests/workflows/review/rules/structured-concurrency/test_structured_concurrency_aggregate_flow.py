from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[5] / "mcp-server"))

from testSupport.workflows.review.rules.structured_concurrency.structured_concurrency_flow_case import (
    StructuredConcurrencyFlowCase,
)

"""
solid-name: TestStructuredConcurrencyAggregateFlow
solid-category: integration-test
solid-spec: [SPEC-039, SPEC-055, SPEC-083]
solid-description: Verifies that the structured concurrency rule included in an aggregate batch completes after the last pending classifier is submitted.
"""


class TestStructuredConcurrencyAggregateFlow(StructuredConcurrencyFlowCase):
    __test__ = True

    def test_combined_partial_submission_scores_facts_and_keeps_missing_classifier_pending(
        self,
    ) -> None:
        workflow = self.harness.project_root / "workflow.yaml"
        workflow.write_text(
            "id: concurrency-aggregate-test\n"
            "name: Concurrency Aggregate Test\n"
            "max_turns: 10\n"
            "steps:\n"
            "  - id: targets\n"
            "    prompt: Identify the test target.\n"
            "    outputs:\n"
            "      - name: units\n"
            "        type: data\n"
            "        schema: {type: array, items: {type: object}}\n"
            "  - group: aggregate_reviews\n"
            "    execution: {mode: aggregate}\n"
            "    presentation: {mode: combined}\n"
            "    steps:\n"
            "      - include: {workflow: structured-concurrency}\n"
            "        as: review\n"
            "        depends_on: [targets]\n"
            "        for_each:\n"
            "          source: '{{steps.targets.outputs.units}}'\n"
            "          mode: batch\n"
            "          label: '{{item.target.name}}'\n"
            "        with:\n"
            "          review_unit: '{{item}}'\n",
            encoding="utf-8",
        )
        orchestrator = self.harness.orchestrator
        initial = orchestrator.flow_start(str(workflow))
        started = orchestrator.flow_next(
            {
                initial.steps[0].instance_id: {
                    "units": [{"target": {"name": self.harness.fixture.name}}],
                }
            }
        )
        self.assertIsNone(started.error, started.error)
        self.assertEqual(len(started.steps), 6)
        self.assertTrue(
            all(step.batch.mode.value == "aggregate" for step in started.steps)
        )
        batch = started.steps[0].batch

        pending = orchestrator.flow_next(
            {
                batch.label: {
                    batch.workflow_alias: {
                        item.step_id: item.output
                        for item in self.SCENARIO.analysis[:-1]
                    }
                }
            }
        )

        self.assertIsNone(pending.error, pending.error)
        self.assertEqual(len(pending.steps), 1)
        self.assertTrue(pending.steps[0].step_id.endswith("classify_durations"))
        last = self.SCENARIO.analysis[-1]
        completed = orchestrator.flow_next(
            {batch.label: {batch.workflow_alias: {last.step_id: last.output}}}
        )

        self.assertEqual(completed.status, "done", completed.error)
        result = self.harness.results.aggregate_result(initial.run_id).rule_results[0]
        self.assertEqual(
            [metric.value for metric in result.metrics], [1, 1, 1, 3, 1, 1]
        )
        self.assertTrue(all(metric.derivation is not None for metric in result.metrics))
