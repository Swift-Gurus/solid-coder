from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[5] / "mcp-server"))

from harness.step.sibling_batch_step_selector_factory import (
    SiblingBatchStepSelectorFactory,
)
from harness.support.operation_workflow_integration_driver import (
    OperationWorkflowIntegrationDriver,
)
from review.review_operation_registrations_factory import (
    ReviewOperationRegistrationsFactory,
)

from testSupport.harness.workflow.bundled_review_rule_policy_writer import (
    BundledReviewRulePolicyWriter,
)
from testSupport.workflows.review.rules.swiftui.swiftui_flow_case import (
    SwiftUIFlowCase,
)

"""
solid-name: TestSwiftUIAggregateFlow
solid-category: integration-test
solid-spec: [SPEC-039, SPEC-055, SPEC-057, SPEC-083]
solid-description: Verifies that an aggregate submission runs the SwiftUI rule counts and scores every metric.
"""


class TestSwiftUIAggregateFlow(SwiftUIFlowCase):
    __test__ = True

    def test_aggregate_submission_runs_counts_and_scores_every_metric(self) -> None:
        project_root = self.harness.project_root
        BundledReviewRulePolicyWriter(
            plugin_root=self.PROJECT_ROOT,
            project_root=project_root,
        ).write_only("swiftui")
        driver = OperationWorkflowIntegrationDriver(
            project_root=project_root,
            plugin_root=self.PROJECT_ROOT,
            registrations=ReviewOperationRegistrationsFactory().make(),
        )
        driver.workflow_path = (
            self.PROJECT_ROOT
            / "workflows/review/bundles/solid-file-review-aggregate/workflow.yaml"
        )
        started = driver.start(
            {
                "target": {
                    "kind": "text",
                    "text": self.harness.fixture.source,
                    "virtual_path": str(project_root / "Dashboard.swift"),
                },
                "context_sources": [],
            }
        )
        self.assertIsNone(started.error, started.error)
        selector = SiblingBatchStepSelectorFactory().make()

        ready = driver.advance(
            {
                step.batch.label: {
                    step.batch.workflow_alias: {
                        item.step_id: item.output for item in self.SCENARIO.analysis
                    }
                }
                for step in selector.select(started.steps[0], started.steps)
            }
        )
        self.assertIsNone(ready.error, ready.error)
        completed = driver.advance(
            {
                step.batch.label: {
                    step.batch.workflow_alias: {
                        "vm_injection_style": self.harness.outputs.output_for(
                            "vm_injection_style", False
                        ),
                        "classify_exception": self.harness.outputs.output_for(
                            "classify_exception", False
                        ),
                    }
                }
                for step in selector.select(ready.steps[0], ready.steps)
            }
        )

        self.assertEqual(completed.status, "done", completed.error)
        results = self.harness.results.aggregate_result(started.run_id).rule_results
        self.assertEqual(len(results), 2)
        result = next(
            result for result in results if result.provenance.source_index == 1
        )
        self.assertEqual(
            [metric.value for metric in result.metrics],
            [2, 8, 2, 2, "concrete", 0, 1, 1, 1, 1],
        )
        self.assertTrue(
            all(
                metric.derivation is not None
                for metric in result.metrics
                if metric.metric_id != "SUI-5"
            )
        )
