from collections.abc import Callable
from typing import Protocol

from harness.flow.flow_next_result import FlowNextResult
from harness.run.active_run_locating import ActiveRunLocating
from harness.run.active_run_location import ActiveRunLocation
from harness.storage.run_locking import RunLocking

"""
solid-name: FlowStepEntering
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for entering an active workflow run before advancing its turn.
"""


class FlowStepEntering(Protocol):
    def advance(
        self,
        run_id: str | None,
        turn: Callable[[ActiveRunLocation], FlowNextResult],
    ) -> FlowNextResult: ...


"""
solid-name: FlowStepEntry
solid-category: service
solid-spec: [SPEC-080]
solid-description: Locates an active workflow and holds its run lock during a step.
"""


class FlowStepEntry(FlowStepEntering):
    def __init__(self, locations: ActiveRunLocating, locks: RunLocking | None) -> None:
        self._locations = locations
        self._locks = locks

    def advance(
        self,
        run_id: str | None,
        turn: Callable[[ActiveRunLocation], FlowNextResult],
    ) -> FlowNextResult:
        location = self._locations.locate(run_id)
        if self._locks is not None:
            with self._locks.lock(location.run_dir / ".run.lock"):
                return turn(location)
        return turn(location)
