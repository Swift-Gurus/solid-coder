"""Holds a parent advance until its parallel frontier becomes actionable."""

from collections.abc import Callable
from typing import Protocol

from harness.flow.flow_next_result import FlowNextResult
from harness.run.active_run_location import ActiveRunLocation

"""
solid-name: DelegationProgressReading
solid-category: abstraction
solid-spec: [SPEC-081]
solid-description: Contract for observing meaningful progress at an owned delegation frontier.
"""


class DelegationProgressReading(Protocol):
    def read(self, owner: ActiveRunLocation) -> tuple: ...


"""
solid-name: ParallelDelegationWaiting
solid-category: abstraction
solid-spec: [SPEC-081]
solid-description: Contract for awaiting actionable parallel delegation work.
"""


class ParallelDelegationWaiting(Protocol):
    def finish(
        self,
        location: ActiveRunLocation,
        result: FlowNextResult,
        advance: Callable[[], FlowNextResult],
    ) -> FlowNextResult: ...


"""
solid-name: ParallelDelegationWaiter
solid-category: service
solid-spec: [SPEC-081]
solid-description: Waits for a parallel group's lifecycle changes and resumes the owner at its next actionable frontier.
"""


class ParallelDelegationWaiter(ParallelDelegationWaiting):
    def __init__(
        self,
        progress: DelegationProgressReading,
        cancelled: Callable[[float], bool],
        interval: float = 0.25,
    ) -> None:
        self._progress = progress
        self._cancelled = cancelled
        self._interval = interval

    def finish(
        self,
        location: ActiveRunLocation,
        result: FlowNextResult,
        advance: Callable[[], FlowNextResult],
    ) -> FlowNextResult:
        while (
            result.wait is not None and result.wait.parallel and not result.delegations
        ):
            if self._cancelled(0):
                raise RuntimeError(
                    "MCP completion wait cancelled; the workflow can be resumed"
                )
            before = self._progress.read(location)
            result = advance()
            if (
                result.wait is not None
                and result.wait.parallel
                and not result.delegations
            ):
                self._observe_change(location, before)
        return result

    def _observe_change(self, location: ActiveRunLocation, before: tuple) -> None:
        while self._progress.read(location) == before:
            if self._cancelled(self._interval):
                raise RuntimeError(
                    "MCP completion wait cancelled; the workflow can be resumed"
                )
