"""Persists unexpected failures during isolated workflow submissions."""

from __future__ import annotations

from harness.flow.flow_next_result import FlowNextResult
from harness.flow.flow_stepping import FlowStepping
from harness.run.active_run_locating import ActiveRunLocating
from harness.run.event_appender import EventAppending
from harness.run.event_replaying import EventReplaying

"""
solid-name: IsolatedFlowFailureGuard
solid-category: decorator
solid-description: Records fatal isolated submission failures without changing ordinary workflow submissions.
"""


class IsolatedFlowFailureGuard(FlowStepping):
    def __init__(
        self,
        stepper: FlowStepping,
        run_locator: ActiveRunLocating,
        event_replayer: EventReplaying,
        event_appender: EventAppending,
    ) -> None:
        self._stepper = stepper
        self._run_locator = run_locator
        self._event_replayer = event_replayer
        self._event_appender = event_appender

    def flow_next(
        self, outputs: dict | None = None, run_id: str | None = None
    ) -> FlowNextResult:
        if run_id is None:
            return self._stepper.flow_next(outputs, run_id)

        try:
            return self._stepper.flow_next(outputs, run_id)
        except Exception as error:
            try:
                terminal = self._record_failure(run_id, error)
            except Exception as persistence_error:
                raise error from persistence_error
            if terminal is not None:
                return terminal
            raise

    def _record_failure(self, run_id: str, error: Exception) -> FlowNextResult | None:
        location = self._run_locator.locate(run_id)
        state = self._event_replayer.replay(location.events_path)
        if state.status == "failed" and state.error is not None:
            return FlowNextResult(status=state.status, error=state.error)
        if state.status == "in_progress":
            detail = str(error) or type(error).__name__
            self._event_appender.append(
                location.events_path,
                "run_failed",
                {"run_id": run_id, "error": f"Flow failed: {detail}"},
            )
        return None
