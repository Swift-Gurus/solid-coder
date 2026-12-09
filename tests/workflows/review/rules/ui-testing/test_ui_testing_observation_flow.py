from __future__ import annotations

import sys
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(_PROJECT_ROOT / "mcp-server"))

from testSupport.workflows.review.rules.ui_testing.ui_testing_validation_scenario import (
    UI_TESTING_VALIDATION_SCENARIO,
)
from testSupport.workflows.review.validation.rule_validation_flow_case import (
    RuleValidationFlowCase,
)

"""
solid-name: TestUITestingObservationFlow
solid-category: integration-test
solid-spec: [SPEC-039, SPEC-055, SPEC-083]
solid-description: Verifies that observation-level exceptions exclude only matching UI test metrics and that observations without evidence are rejected.
"""


class TestUITestingObservationFlow(RuleValidationFlowCase):
    __test__ = True
    PROJECT_ROOT = _PROJECT_ROOT
    SCENARIO = UI_TESTING_VALIDATION_SCENARIO

    def test_observation_exception_excludes_only_matching_metric(self) -> None:
        started = self.harness.starter.start()
        observations = [
            {
                **observation,
                "is_exception": observation["location"] == "CheckoutUITests",
            }
            for observation in self.SCENARIO.analysis[0].output["observations"]
        ]

        exception = self.harness.orchestrator.flow_next(
            {
                started.steps[0].instance_id: {"observations": observations},
            }
        )
        completed = self.harness.orchestrator.flow_next(
            {
                exception.steps[0].instance_id: {
                    "is_exception": False,
                    "additional_info": {
                        "reasoning": "Only the lifecycle observation is exempt.",
                        "evidence": "All flow, grouping, synchronization, and identifier findings remain.",
                    },
                },
            }
        )

        self.assertEqual(completed.status, "done", completed.error)
        result = self.harness.results.rule_result(started.run_id)
        metrics = {metric.metric_id: metric for metric in result.metrics}
        self.assertEqual(metrics["UITEST-2"].value, 0)
        self.assertEqual(metrics["UITEST-2"].severity, "COMPLIANT")
        self.assertEqual(metrics["UITEST-4"].value, 9)
        self.assertEqual(result.severity, "SEVERE")

    def test_rejects_an_observation_without_required_evidence(self) -> None:
        started = self.harness.starter.start()
        invalid = dict(self.SCENARIO.analysis[0].output["observations"][0])
        invalid.pop("evidence")

        rejected = self.harness.orchestrator.flow_next(
            {
                started.steps[0].instance_id: {"observations": [invalid]},
            }
        )

        self.assertEqual(rejected.status, "ready")
        self.assertEqual(
            [step.step_id for step in rejected.steps],
            ["classify_ui_test_observations"],
        )
        self.assertIn("evidence", rejected.steps[0].rejection_reason)
