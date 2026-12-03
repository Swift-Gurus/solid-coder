"""Coordinates terminal workflow-run state."""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path

from harness.attempt.attempt_exhaustion_evaluating import AttemptExhaustionEvaluating
from harness.attempt.attempt_exhaustion_message_building import (
    AttemptExhaustionMessageBuilding,
)
from harness.delegation.delegation_driver_retiring import DelegationDriverRetiring
from harness.delegation.delegation_state_reader import DelegationStateReading
from harness.flow.flow_next_result import FlowNextResult
from harness.models import FlowDef, RunState
from harness.run.active_run_pointer_storing import ActiveRunPointerStoring
from harness.run.event_appender import EventAppending
from harness.run.run_completion_checking import RunCompletionChecking
from harness.run.run_completion_finalizing import RunCompletionFinalizing
from harness.run.run_timeout_message_building import RunTimeoutMessageBuilding

"""
solid-name: RunCompletionChecker
solid-category: service
solid-spec: [SPEC-031, SPEC-037]
solid-description: Coordinates completed, exhausted, and timed-out workflow-run terminal states.
"""


class RunCompletionChecker(RunCompletionChecking):
    def __init__(
        self,
        event_appender: EventAppending,
        active_run: ActiveRunPointerStoring,
        exhaustion_evaluator: AttemptExhaustionEvaluating,
        exhaustion_message_builder: AttemptExhaustionMessageBuilding,
        timeout_message_builder: RunTimeoutMessageBuilding,
        finalizer: RunCompletionFinalizing,
        delegations: DelegationStateReading | None = None,
        driver_retirement: DelegationDriverRetiring | None = None,
    ) -> None:
        self._event_appender = event_appender
        self._active_run = active_run
        self._exhaustion_evaluator = exhaustion_evaluator
        self._exhaustion_message_builder = exhaustion_message_builder
        self._timeout_message_builder = timeout_message_builder
        self._finalizer = finalizer
        self._delegations = delegations
        self._driver_retirement = driver_retirement

    def check(
        self,
        base_dir: Path,
        run_id: str,
        events_path: str,
        flow_def: FlowDef,
        run_state: RunState,
    ) -> FlowNextResult | None:
        if run_state.status in {"done", "failed", "timed_out", "cancelled"}:
            self._retire_drivers(run_id)
            return FlowNextResult(
                status=run_state.status, error=run_state.terminal_reason
            )
        linked = run_state.delegation_id is not None
        run_dir = Path(events_path).parent if linked else base_dir / run_id
        delegated = (
            self._delegations.read(run_id)
            if self._delegations is not None
            else run_state.delegations
        )
        if delegated.outstanding:
            return None
        if delegated.closure is not None:
            outcome = delegated.closure
            self._record_terminal(
                base_dir,
                linked,
                events_path,
                f"run_{outcome.status}",
                {"run_id": run_id, "reason": outcome.reason},
            )
            return FlowNextResult(status=outcome.status, error=outcome.reason)
        if delegated.failure is not None:
            failed = delegated.failure
            reason = (
                f"Delegated workflow '{failed.assignment.invocation.flow}' "
                f"({failed.assignment.invocation.instance_id}) exhausted its attempts: "
                f"{failed.attempt.failure}"
            )
            self._record_terminal(
                base_dir,
                linked,
                events_path,
                "run_failed",
                {
                    "run_id": run_id,
                    "assignment_id": failed.assignment.assignment_id,
                    "reason": reason,
                },
            )
            return FlowNextResult(status="failed", error=reason)
        all_step_ids = {s.id for s in flow_def.steps}
        terminal_step_ids = set(run_state.completed).union(run_state.skipped)
        workflow_condition = run_state.workflow_condition_decision
        workflow_skipped = (
            workflow_condition is not None and not workflow_condition.matched
        )
        if workflow_skipped or all_step_ids.issubset(terminal_step_ids):
            self._finalizer.finalize(
                run_dir,
                events_path,
                flow_def,
                replace(run_state, delegations=delegated),
            )
            self._record_terminal(
                base_dir, linked, events_path, "run_completed", {"run_id": run_id}
            )
            return FlowNextResult(status="done")

        exhausted = self._exhaustion_evaluator.evaluate(flow_def, run_state)
        if exhausted is not None:
            self._record_terminal(
                base_dir,
                linked,
                events_path,
                "run_failed",
                {
                    "run_id": run_id,
                    "step_id": exhausted.step_id,
                    "attempt_id": exhausted.attempt_id,
                },
            )
            return FlowNextResult(
                status="failed",
                error=self._exhaustion_message_builder.build(
                    exhausted,
                    run_state,
                    events_path,
                ),
            )

        if run_state.turn_count >= flow_def.max_turns:
            self._record_terminal(
                base_dir, linked, events_path, "run_timed_out", {"run_id": run_id}
            )
            return FlowNextResult(
                status="timed_out",
                error=self._timeout_message_builder.build(
                    flow_def,
                    run_state,
                    events_path,
                ),
            )

        return None

    def _record_terminal(
        self,
        base_dir: Path,
        linked: bool,
        events_path: str,
        event: str,
        payload: dict,
    ) -> None:
        self._event_appender.append(events_path, event, payload)
        if not linked:
            self._active_run.delete(base_dir)
        self._retire_drivers(payload["run_id"])

    def _retire_drivers(self, run_id: str) -> None:
        if self._driver_retirement is not None:
            self._driver_retirement.retire(run_id)
