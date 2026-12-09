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
solid-name: TestUnitTestingRejectionFlow
solid-category: integration-test
solid-spec: [SPEC-039, SPEC-055, SPEC-083]
solid-description: Verifies that unit testing classifications missing required evidence or context are rejected and that state classification follows test type classification.
"""


class TestUnitTestingRejectionFlow(UnitTestingFlowCase):
    __test__ = True

    def setUp(self) -> None:
        super().setUp()
        self.state_context = UnitTestingStateContextAssertions(
            self, self.SCENARIO, self.harness.orchestrator
        )

    def test_test_type_is_available_before_state_classification(self) -> None:
        started = self.harness.starter.start()
        self.assertNotIn(
            "test_1.classify_shared_test_state",
            {step.step_id for step in started.steps},
        )
        self.state_context.assert_available_after_test_types(started)

    def test_rejects_classification_without_evidence(self) -> None:
        started = self.harness.starter.start()
        type_step = next(
            step
            for step in started.steps
            if step.step_id == "test_1.classify_test_type"
        )
        current = self.harness.orchestrator.flow_next(
            {type_step.instance_id: self.SCENARIO.analysis[0].output}
        )
        output = self.SCENARIO.analysis[1].output
        del output["state"][0]["evidence"]
        step = next(
            item
            for item in current.steps
            if item.step_id == "test_1.classify_shared_test_state"
        )
        rejected = self.harness.orchestrator.flow_next({step.instance_id: output})
        self.assertEqual(rejected.status, "ready")
        retry = next(item for item in rejected.steps if item.step_id == step.step_id)
        self.assertIn("evidence", retry.rejection_reason)

    def test_organization_requires_the_test_support_logic_classification(self) -> None:
        started = self.harness.starter.start()
        output = self.SCENARIO.analysis[6].output
        del output["files"][0]["has_test_support_logic"]
        step = next(
            item
            for item in started.steps
            if item.step_id == "test_2.classify_test_organization"
        )
        rejected = self.harness.orchestrator.flow_next({step.instance_id: output})
        retry = next(item for item in rejected.steps if item.step_id == step.step_id)
        self.assertIn("has_test_support_logic", retry.rejection_reason)

    def test_empty_collection_requires_an_evidenced_model_assessment(self) -> None:
        started = self.harness.starter.start()
        step = next(
            item
            for item in started.steps
            if item.step_id == "test_2.classify_test_phases"
        )
        rejected = self.harness.orchestrator.flow_next(
            {step.instance_id: {"phases": []}}
        )
        retry = next(item for item in rejected.steps if item.step_id == step.step_id)
        self.assertIn("additional_info", retry.rejection_reason)
        rejected = self.harness.orchestrator.flow_next(
            {
                retry.instance_id: {
                    "phases": [],
                    "additional_info": {
                        "reasoning": "Reviewed phases.",
                        "evidence": "",
                    },
                }
            }
        )
        retry = next(item for item in rejected.steps if item.step_id == step.step_id)
        self.assertIn("evidence", retry.rejection_reason)
