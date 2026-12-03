from pathlib import Path
from typing import Protocol

from harness.delegation.delegation_frontier import DelegationFrontierAdvancing
from harness.delegation.delegation_frontier_state import DelegationFrontierState
from harness.run.event_run_location_assembling import EventRunLocationAssembling
from harness.run.run_snapshot import RunSnapshot

"""
solid-name: RunDelegationAdvancing
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for advancing delegation from an executing workflow's run context.
"""


class RunDelegationAdvancing(Protocol):
    def advance(
        self, base_dir: Path, run_id: str, events_path: str, snapshot: RunSnapshot
    ) -> DelegationFrontierState: ...


"""
solid-name: LocatedDelegationFrontier
solid-category: adapter
solid-spec: [SPEC-080]
solid-description: Advances delegated work at the workflow location recovered from its event path.
"""


class LocatedDelegationFrontier(RunDelegationAdvancing):
    def __init__(
        self,
        locations: EventRunLocationAssembling,
        frontier: DelegationFrontierAdvancing,
    ) -> None:
        self._locations = locations
        self._frontier = frontier

    def advance(
        self, base_dir: Path, run_id: str, events_path: str, snapshot: RunSnapshot
    ) -> DelegationFrontierState:
        location = self._locations.from_events(run_id, events_path, base_dir)
        return self._frontier.advance(location, snapshot)
