"""
solid-name: test_run_completion_checker
solid-category: unit-test
solid-spec: [SPEC-031, SPEC-039]
solid-description: Tests terminal-state detection and completion finalization for workflow runs.
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str((Path(__file__).resolve().parents[4]) / "mcp-server"))

from harness.attempt.attempt_exhaustion_evaluator import AttemptExhaustionEvaluator
from harness.attempt.attempt_exhaustion_message_builder import (
    AttemptExhaustionMessageBuilder,
)
from harness.condition.comparison_condition import ComparisonCondition
from harness.condition.condition_operator import ConditionOperator
from harness.condition.unavailable_condition_evidence import (
    UnavailableConditionEvidence,
)
from harness.models import FlowDef, RunState, StepDef
from harness.run.run_completion_checker import RunCompletionChecker
from harness.run.run_timeout_message_builder import RunTimeoutMessageBuilder
from harness.step.step_skip import StepSkip
from harness.workflow.workflow_condition_decision import WorkflowConditionDecision
from harness.workflow.workflow_expression import WorkflowExpression


class SpyEventAppender:
    def __init__(self) -> None:
        self.events: list[tuple] = []

    def append(self, path: str, event_type: str, payload: dict) -> None:
        self.events.append((path, event_type, payload))


class SpyActiveRunPointer:
    def __init__(self) -> None:
        self.deleted_for: list[Path] = []

    def read(self, base_dir: Path) -> str:
        raise NotImplementedError

    def write(self, base_dir: Path, run_id: str) -> None:
        raise NotImplementedError

    def delete(self, base_dir: Path) -> None:
        self.deleted_for.append(base_dir)


class SpyRunCompletionFinalizer:
    def __init__(self) -> None:
        self.run_directories: list[Path] = []

    def finalize(
        self,
        run_directory: Path,
        events_path: str,
        flow_def: FlowDef,
        run_state: RunState,
    ) -> None:
        self.run_directories.append(run_directory)


def _flow(max_turns: int = 10) -> FlowDef:
    return FlowDef(
        name="test_flow",
        max_turns=max_turns,
        steps=[StepDef(id="step-a", prompt="Do step-a")],
    )


def _make_sut(
    appender: SpyEventAppender,
    active_run: SpyActiveRunPointer,
    finalizer: SpyRunCompletionFinalizer,
) -> RunCompletionChecker:
    return RunCompletionChecker(
        event_appender=appender,
        active_run=active_run,
        exhaustion_evaluator=AttemptExhaustionEvaluator(),
        exhaustion_message_builder=AttemptExhaustionMessageBuilder(),
        timeout_message_builder=RunTimeoutMessageBuilder(),
        finalizer=finalizer,
    )


class TestRunCompletionChecker(unittest.TestCase):
    def test_returns_done_and_clears_active_run_when_all_steps_complete(self):
        appender = SpyEventAppender()
        active_run = SpyActiveRunPointer()
        finalizer = SpyRunCompletionFinalizer()
        sut = _make_sut(appender, active_run, finalizer)
        run_state = RunState(
            completed={"step-a": None}, running=[], turn_count=1, status="in_progress"
        )

        result = sut.check(
            Path("/runs"), "run-1", "/run/events.jsonl", _flow(), run_state
        )

        self.assertEqual(result.status, "done")
        self.assertEqual(
            appender.events,
            [("/run/events.jsonl", "run_completed", {"run_id": "run-1"})],
        )
        self.assertEqual(active_run.deleted_for, [Path("/runs")])
        self.assertEqual(finalizer.run_directories, [Path("/runs/run-1")])

    def test_returns_done_when_all_steps_are_terminally_skipped(self):
        appender = SpyEventAppender()
        active_run = SpyActiveRunPointer()
        sut = _make_sut(appender, active_run, SpyRunCompletionFinalizer())
        skip = StepSkip(
            step_id="step-a",
            instance_id="step-a-1",
            condition=ComparisonCondition(
                reference=WorkflowExpression(value="params.enabled"),
                operator=ConditionOperator.EQUALS,
                expected=True,
            ),
            evidence=UnavailableConditionEvidence(matched=False),
        )
        run_state = RunState(
            completed={},
            skipped={"step-a": skip},
            running=[],
            turn_count=0,
            status="in_progress",
        )

        result = sut.check(
            Path("/runs"),
            "run-1",
            "/run/events.jsonl",
            _flow(),
            run_state,
        )

        self.assertEqual(result.status, "done")
        self.assertEqual(
            appender.events,
            [("/run/events.jsonl", "run_completed", {"run_id": "run-1"})],
        )
        self.assertEqual(active_run.deleted_for, [Path("/runs")])

    def test_returns_done_when_workflow_condition_is_false(self):
        appender = SpyEventAppender()
        active_run = SpyActiveRunPointer()
        sut = _make_sut(appender, active_run, SpyRunCompletionFinalizer())
        condition = ComparisonCondition(
            reference=WorkflowExpression(value="params.enabled"),
            operator=ConditionOperator.EQUALS,
            expected=True,
        )
        run_state = RunState(
            completed={},
            running=[],
            turn_count=0,
            status="in_progress",
            workflow_condition_decision=WorkflowConditionDecision(
                condition=condition,
                evidence=UnavailableConditionEvidence(matched=False),
            ),
        )

        result = sut.check(
            Path("/runs"),
            "run-1",
            "/run/events.jsonl",
            _flow(),
            run_state,
        )

        self.assertEqual(result.status, "done")
        self.assertEqual(
            appender.events,
            [("/run/events.jsonl", "run_completed", {"run_id": "run-1"})],
        )
        self.assertEqual(active_run.deleted_for, [Path("/runs")])

    def test_returns_timed_out_and_clears_active_run_when_max_turns_reached(self):
        appender = SpyEventAppender()
        active_run = SpyActiveRunPointer()
        sut = _make_sut(appender, active_run, SpyRunCompletionFinalizer())
        run_state = RunState(
            completed={}, running=["step-a"], turn_count=5, status="in_progress"
        )

        result = sut.check(
            Path("/runs"), "run-1", "/run/events.jsonl", _flow(max_turns=5), run_state
        )

        self.assertEqual(result.status, "timed_out")
        self.assertEqual(
            result.error,
            "Flow timed out — reached the flow's max_turns limit (5 turns) with step(s) still pending: "
            "step-a. Full run log: /run/events.jsonl. Stop here — do not retry or continue this flow. "
            "Report this to the user and wait for their instructions.",
        )
        self.assertEqual(
            appender.events,
            [("/run/events.jsonl", "run_timed_out", {"run_id": "run-1"})],
        )
        self.assertEqual(active_run.deleted_for, [Path("/runs")])

    def test_returns_none_when_run_is_still_in_progress(self):
        appender = SpyEventAppender()
        active_run = SpyActiveRunPointer()
        sut = _make_sut(appender, active_run, SpyRunCompletionFinalizer())
        run_state = RunState(
            completed={}, running=[], turn_count=1, status="in_progress"
        )

        result = sut.check(
            Path("/runs"), "run-1", "/run/events.jsonl", _flow(max_turns=10), run_state
        )

        self.assertIsNone(result)
        self.assertEqual(appender.events, [])
        self.assertEqual(active_run.deleted_for, [])

    def test_returns_failed_and_clears_active_run_when_a_step_exhausts_max_attempts(
        self,
    ):
        appender = SpyEventAppender()
        active_run = SpyActiveRunPointer()
        sut = _make_sut(appender, active_run, SpyRunCompletionFinalizer())
        flow_def = FlowDef(
            name="test_flow",
            max_turns=10,
            steps=[StepDef(id="step-a", prompt="p", max_attempts=3)],
        )
        run_state = RunState(
            completed={},
            running=[],
            turn_count=1,
            status="in_progress",
            attempts_used={"step-a": 3},
            rejection_reasons={"step-a": "12345 is not of type 'string'"},
        )

        result = sut.check(
            Path("/runs"), "run-1", "/run/events.jsonl", flow_def, run_state
        )

        self.assertEqual(result.status, "failed")
        self.assertEqual(
            result.error,
            "Flow failed — step 'step-a' exhausted all 3 attempt(s). Last rejection: 12345 is not of type "
            "'string'. Full run log: /run/events.jsonl. Stop here — do not retry or continue this flow. "
            "Report this failure to the user and wait for their instructions.",
        )
        self.assertEqual(
            appender.events,
            [
                (
                    "/run/events.jsonl",
                    "run_failed",
                    {
                        "run_id": "run-1",
                        "step_id": "step-a",
                        "attempt_id": "step-a",
                    },
                )
            ],
        )
        self.assertEqual(active_run.deleted_for, [Path("/runs")])

    def test_ignores_attempts_used_for_an_already_completed_step(self):
        appender = SpyEventAppender()
        active_run = SpyActiveRunPointer()
        sut = _make_sut(appender, active_run, SpyRunCompletionFinalizer())
        flow_def = FlowDef(
            name="test_flow",
            max_turns=10,
            steps=[
                StepDef(id="step-a", prompt="p", max_attempts=3),
                StepDef(id="step-b", prompt="p"),
            ],
        )
        run_state = RunState(
            completed={"step-a": None},
            running=[],
            turn_count=1,
            status="in_progress",
            attempts_used={"step-a": 5},
        )

        result = sut.check(
            Path("/runs"), "run-1", "/run/events.jsonl", flow_def, run_state
        )

        self.assertIsNone(result)
        self.assertEqual(appender.events, [])


if __name__ == "__main__":
    unittest.main()
