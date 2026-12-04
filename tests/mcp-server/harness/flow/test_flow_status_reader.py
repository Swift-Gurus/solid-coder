"""
solid-name: test_flow_status_reader
solid-category: unit-test
solid-spec: [SPEC-031]
solid-description: Tests reading the active run's status snapshot, and the no-active-run fallback.
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path
from unittest.mock import Mock

sys.path.insert(0, str((Path(__file__).resolve().parents[4]) / "mcp-server"))

from harness.condition.comparison_condition import ComparisonCondition
from harness.condition.condition_operator import ConditionOperator
from harness.condition.unavailable_condition_evidence import (
    UnavailableConditionEvidence,
)
from harness.flow.flow_status_reader import FlowStatusReader
from harness.interpolation.interpolation_error import InterpolationError
from harness.models import FlowDef, RunState, StepInstance
from harness.run.active_run_location import ActiveRunLocation
from harness.run.event_replaying import EventReplaying
from harness.run.run_metadata import RunMetadata
from harness.run.run_snapshot import RunSnapshot
from harness.step.step_skip import StepSkip
from harness.workflow.workflow_condition_decision import WorkflowConditionDecision
from harness.workflow.workflow_expression import WorkflowExpression


class StubConditionSerializer:
    def serialize(self, condition) -> dict[str, object]:
        return {
            "ref": f"{{{{{condition.reference.value}}}}}",
            condition.operator.value: condition.expected,
        }


class RaisingRunLocator:
    def locate(self, run_id=None) -> ActiveRunLocation:
        raise FileNotFoundError("No active run")


class StubRunLocator:
    def __init__(self, location: ActiveRunLocation) -> None:
        self._location = location

    def locate(self, run_id=None) -> ActiveRunLocation:
        return self._location


class StubFlowLoader:
    def __init__(self, flow_def: FlowDef) -> None:
        self._flow_def = flow_def

    def load(self, path: str, search_paths: list[str]) -> FlowDef:
        return self._flow_def


class StubRunSnapshotResolver:
    def __init__(
        self,
        snapshot: RunSnapshot | None = None,
        error: InterpolationError | None = None,
    ) -> None:
        self._snapshot = snapshot
        self._error = error
        self.params = None

    def resolve(
        self,
        events_path: str,
        flow_def: FlowDef,
        params: dict,
        *,
        step_ids: set[str] | None = None,
    ) -> RunSnapshot:
        self.params = params
        if self._error is not None:
            raise self._error
        return self._snapshot


class StubRunMetadataStore:
    def __init__(self, params: dict | None = None) -> None:
        self._metadata = RunMetadata(params=params or {})

    def read(self, run_dir: Path) -> RunMetadata:
        return self._metadata


class TestFlowStatusReader(unittest.TestCase):
    def test_returns_no_active_run_when_locator_raises_file_not_found(self):
        flow_def = FlowDef(name="", max_turns=0, steps=[])
        sut = FlowStatusReader(
            run_locator=RaisingRunLocator(),
            metadata_store=StubRunMetadataStore(),
            flow_loader=StubFlowLoader(flow_def),
            run_snapshot_resolver=StubRunSnapshotResolver(
                RunSnapshot(
                    run_state=RunState(
                        completed={}, running=[], turn_count=0, status="not_started"
                    ),
                    flow_def=flow_def,
                    ready=[],
                )
            ),
            condition_serializer=StubConditionSerializer(),
            event_replayer=Mock(spec=EventReplaying),
        )

        result = sut.flow_status()

        self.assertEqual(result.status, "no_active_run")
        self.assertEqual(result.run_id, "")

    def test_returns_status_snapshot_for_active_run(self):
        location = ActiveRunLocation(
            run_id="run-1",
            base_dir=Path("/runs"),
            run_dir=Path("/runs/run-1"),
            events_path="/runs/run-1/events.jsonl",
            workflow_path="/runs/run-1/workflow.yaml",
        )
        flow_def = FlowDef(name="code_review", max_turns=10, steps=[])
        instance = StepInstance(
            step_id="step-b", instance_id="step-b-1", item=None, prompt="Do step-b"
        )
        skip = StepSkip(
            step_id="step-c",
            instance_id="step-c-1",
            condition=ComparisonCondition(
                reference=WorkflowExpression(value="params.enabled"),
                operator=ConditionOperator.EQUALS,
                expected=True,
            ),
            evidence=UnavailableConditionEvidence(matched=False),
        )
        run_state = RunState(
            completed={"step-a": None},
            skipped={"step-c": skip},
            skipped_instances={"step-c-1": skip},
            running=["step-b"],
            turn_count=1,
            status="in_progress",
            workflow_condition_decision=WorkflowConditionDecision(
                condition=ComparisonCondition(
                    reference=WorkflowExpression(value="params.workflow_enabled"),
                    operator=ConditionOperator.EQUALS,
                    expected=True,
                ),
                evidence=UnavailableConditionEvidence(matched=False),
            ),
        )
        snapshot_resolver = StubRunSnapshotResolver(
            RunSnapshot(
                run_state=run_state,
                flow_def=flow_def,
                ready=[instance],
            )
        )
        sut = FlowStatusReader(
            run_locator=StubRunLocator(location),
            metadata_store=StubRunMetadataStore({"target": {"kind": "text"}}),
            flow_loader=StubFlowLoader(flow_def),
            run_snapshot_resolver=snapshot_resolver,
            condition_serializer=StubConditionSerializer(),
            event_replayer=Mock(spec=EventReplaying),
        )

        result = sut.flow_status()

        self.assertEqual(result.flow, "code_review")
        self.assertEqual(result.run_id, "run-1")
        self.assertEqual(result.status, "in_progress")
        self.assertEqual(result.turn_count, 1)
        self.assertEqual(result.max_turns, 10)
        self.assertEqual(result.completed, ["step-a"])
        self.assertEqual(result.skipped[0].step_id, "step-c")
        self.assertEqual(
            result.skipped[0].condition,
            {"ref": "{{params.enabled}}", "equals": True},
        )
        self.assertEqual(result.running, ["step-b"])
        self.assertEqual(result.pending, ["step-b"])
        self.assertEqual(
            snapshot_resolver.params,
            {"target": {"kind": "text"}},
        )
        self.assertFalse(result.workflow_condition.matched)
        self.assertEqual(
            result.workflow_condition.condition,
            {"ref": "{{params.workflow_enabled}}", "equals": True},
        )

    def test_returns_clean_error_status_when_interpolation_fails(self):
        location = ActiveRunLocation(
            run_id="run-1",
            base_dir=Path("/runs"),
            run_dir=Path("/runs/run-1"),
            events_path="/runs/run-1/events.jsonl",
            workflow_path="/runs/run-1/workflow.yaml",
        )
        flow_def = FlowDef(name="code_review", max_turns=10, steps=[])
        sut = FlowStatusReader(
            run_locator=StubRunLocator(location),
            metadata_store=StubRunMetadataStore(),
            flow_loader=StubFlowLoader(flow_def),
            run_snapshot_resolver=StubRunSnapshotResolver(
                error=InterpolationError("bad reference")
            ),
            condition_serializer=StubConditionSerializer(),
            event_replayer=Mock(spec=EventReplaying),
        )

        result = sut.flow_status()

        self.assertEqual(result.status, "error")
        self.assertEqual(result.error, "bad reference")
        self.assertEqual(result.flow, "code_review")
        self.assertEqual(result.run_id, "run-1")


if __name__ == "__main__":
    unittest.main()
