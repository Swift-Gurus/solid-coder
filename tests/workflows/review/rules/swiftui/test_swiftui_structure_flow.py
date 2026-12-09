from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[5] / "mcp-server"))

from harness.run.event_replayer import EventParser

from testSupport.harness.workflow.event_reader import FlowRunEventReader
from testSupport.workflows.review.rules.swiftui.swiftui_flow_case import (
    SwiftUIFlowCase,
)

"""
solid-name: TestSwiftUIStructureFlow
solid-category: integration-test
solid-spec: [SPEC-039, SPEC-055, SPEC-057, SPEC-083]
solid-description: Verifies SwiftUI extrema scoring for equal maximum observations, empty collections, and app entry points.
"""


class TestSwiftUIStructureFlow(SwiftUIFlowCase):
    __test__ = True

    def test_extrema_preserve_equal_maximum_observations(self) -> None:
        checkpoint = self.harness.runner.analyze()
        events = FlowRunEventReader(EventParser()).read(
            self.harness.project_root / "runs" / checkpoint.run_id / "events.jsonl"
        )
        modifier_event = next(
            event
            for event in events
            if event.get("event") == "step_completed"
            and event.get("step_id") == "max_modifier_chain"
        )

        self.assertEqual(modifier_event["outputs"]["value"], 2)
        self.assertEqual(
            modifier_event["metric_derivation"]["projection_evidence"],
            [
                {"index": 0, "value": 2},
                {"index": 1, "value": 2},
            ],
        )

    def test_empty_extrema_collections_use_authored_zero_values(self) -> None:
        started = self.harness.starter.start()
        countable = next(
            step
            for step in started.steps
            if step.step_id == "classify_countable_observations"
        )
        extrema = next(
            step
            for step in started.steps
            if step.step_id == "classify_extrema_observations"
        )
        ready = self.harness.orchestrator.flow_next(
            {
                countable.instance_id: self.SCENARIO.analysis[0].output,
                extrema.instance_id: {
                    "limitations": [],
                    "view_properties": [],
                    "modifier_chains": [],
                },
                next(
                    step.instance_id
                    for step in started.steps
                    if step.step_id == "classify_view_purity"
                ): self.SCENARIO.analysis[2].output,
            }
        )
        self.harness.runner.finish(ready, started.run_id)
        metrics = {
            (metric.metric_id, metric.observation_id): metric.value
            for metric in self.harness.results.rule_result(started.run_id).metrics
        }

        self.assertEqual(metrics[("SUI-1", "value")], 0)
        self.assertEqual(metrics[("SUI-2", "value")], 0)
        self.assertEqual(metrics[("SUI-3", "value")], 0)

    def test_app_entry_exempts_depth_but_not_size_or_impurity(self) -> None:
        self.SCENARIO.analysis[1].output["view_properties"][0]["is_app_entry_point"] = (
            True
        )

        completed = self.harness.runner.complete()
        metrics = self.harness.results.rule_result(completed.run_id).metrics

        self.assertEqual([metric.value for metric in metrics[:4]], [1, 8, 2, 2])
