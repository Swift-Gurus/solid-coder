"""Validates durable recording of conditionally skipped step instances."""

from __future__ import annotations

import sys
import unittest
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str((Path(__file__).resolve().parents[4]) / "mcp-server"))

from harness.condition.all_condition_serializer import AllConditionSerializer
from harness.condition.any_condition_serializer import AnyConditionSerializer
from harness.condition.comparison_condition import ComparisonCondition
from harness.condition.comparison_condition_evidence import ComparisonConditionEvidence
from harness.condition.comparison_condition_serializer import (
    ComparisonConditionSerializer,
)
from harness.condition.condition_operator import ConditionOperator
from harness.condition.condition_serializer import ConditionSerializer
from harness.condition.not_condition_serializer import NotConditionSerializer
from harness.condition.resolved_condition_value import ResolvedConditionValue
from harness.condition.unsupported_condition_serializer import (
    UnsupportedConditionSerializer,
)
from harness.include.included_workflow_instance import IncludedWorkflowInstance
from harness.include.included_workflow_step_identities import (
    IncludedWorkflowStepIdentities,
)
from harness.include.included_workflow_step_identity import IncludedWorkflowStepIdentity
from harness.step.step_instance import StepInstance
from harness.step.step_skip import StepSkip
from harness.step.step_skip_recorder import StepSkipRecorder
from harness.workflow.workflow_expression import WorkflowExpression


@dataclass
class SpyEventAppender:
    events: list[tuple[str, str, dict]] = field(default_factory=list)

    def append(self, path: str, event_type: str, payload: dict) -> None:
        self.events.append((path, event_type, payload))


class TestStepSkipRecorder(unittest.TestCase):
    def setUp(self) -> None:
        self.appender = SpyEventAppender()
        self.sut = StepSkipRecorder(
            event_appender=self.appender,
            condition_serializer=ConditionSerializer(
                comparison_serializer=ComparisonConditionSerializer(),
                all_serializer=AllConditionSerializer(),
                any_serializer=AnyConditionSerializer(),
                not_serializer=NotConditionSerializer(),
                fallback_serializer=UnsupportedConditionSerializer(),
            ),
        )
        self.condition = ComparisonCondition(
            reference=WorkflowExpression(value="item.language"),
            operator=ConditionOperator.EQUALS,
            expected="swift",
        )

    def test_records_complete_skip_contract_for_each_instance(self) -> None:
        ready = [self._instance(1, skipped=True), self._instance(2, skipped=True)]

        self.sut.record("/run/events.jsonl", ready)

        self.assertEqual(
            [event_type for _, event_type, _ in self.appender.events],
            ["step_skipped", "step_skipped"],
        )
        self.assertEqual(
            [payload["parent_completed"] for _, _, payload in self.appender.events],
            [False, True],
        )
        first = self.appender.events[0][2]
        self.assertEqual(first["step_id"], "review")
        self.assertEqual(first["instance_id"], "review-1")
        self.assertEqual(
            first["condition"],
            {"ref": "{{item.language}}", "equals": "swift"},
        )
        self.assertEqual(first["item"], {"language": "kotlin"})
        self.assertEqual(first["iteration_index"], 0)
        self.assertEqual(
            first["evidence"],
            {
                "kind": "comparison",
                "reference": "item.language",
                "operator": "equals",
                "expected": "swift",
                "actual": {"present": True, "value": "kotlin"},
                "matched": False,
            },
        )

    def test_mixed_instances_leave_parent_completion_to_executable_sibling(
        self,
    ) -> None:
        ready = [self._instance(1, skipped=True), self._instance(2, skipped=False)]

        self.sut.record("/run/events.jsonl", ready)

        self.assertEqual(len(self.appender.events), 1)
        self.assertFalse(self.appender.events[0][2]["parent_completed"])

    def test_records_explicit_child_scope_for_a_skipped_step(self) -> None:
        workflow_instance = IncludedWorkflowInstance(
            alias="review",
            instance_id="workflow-instance-7",
            source_index=0,
            source_item={"language": "kotlin"},
            steps=IncludedWorkflowStepIdentities(
                entries=[
                    IncludedWorkflowStepIdentity(
                        declaration_id="review.inspect",
                        local_step_id="inspect",
                        execution_step_id="opaque-step-a7f4",
                    )
                ]
            ),
        )
        skip = StepSkip(
            step_id="opaque-step-a7f4",
            instance_id="opaque-step-a7f4-1",
            condition=self.condition,
            evidence=self._evidence(),
        )
        instance = StepInstance(
            step_id="opaque-step-a7f4",
            instance_id="opaque-step-a7f4-1",
            item={"language": "kotlin"},
            prompt="Inspect",
            skip=skip,
            workflow_instance=workflow_instance,
        )

        self.sut.record("/run/events.jsonl", [instance])

        event = self.appender.events[0][2]
        self.assertEqual(event["workflow_instance_id"], "workflow-instance-7")
        self.assertEqual(event["local_step_id"], "inspect")
        self.assertEqual(event["workflow_source_index"], 0)

    def _instance(self, index: int, skipped: bool) -> StepInstance:
        instance_id = f"review-{index}"
        return StepInstance(
            step_id="review",
            instance_id=instance_id,
            item={"language": "kotlin" if skipped else "swift"},
            prompt="Review",
            iteration_index=index - 1,
            skip=(
                StepSkip(
                    step_id="review",
                    instance_id=instance_id,
                    condition=self.condition,
                    evidence=self._evidence(),
                    item={"language": "kotlin"},
                    iteration_index=index - 1,
                )
                if skipped
                else None
            ),
        )

    def _evidence(self) -> ComparisonConditionEvidence:
        return ComparisonConditionEvidence(
            reference="item.language",
            operator=ConditionOperator.EQUALS,
            expected="swift",
            actual=ResolvedConditionValue(
                present=True,
                value="kotlin",
            ),
            matched=False,
        )


if __name__ == "__main__":
    unittest.main()
