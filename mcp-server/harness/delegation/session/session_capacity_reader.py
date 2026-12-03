from typing import Protocol

from harness.delegation.session.session_parked_reading import SessionParkedReading
from harness.run.runs_base_dir_resolving import RunsBaseDirResolving

"""
solid-name: SessionCapacityReading
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for observing whether a workflow has yielded productive session capacity.
"""


class SessionCapacityReading(Protocol):
    def is_parked(self, run_id: str) -> bool: ...


"""
solid-name: SessionCapacityReader
solid-category: service
solid-spec: [SPEC-080]
solid-description: Observes the parked state of a linked workflow in the current project.
"""


class SessionCapacityReader(SessionCapacityReading):
    def __init__(
        self, root: RunsBaseDirResolving, parked: SessionParkedReading
    ) -> None:
        self._root = root
        self._parked = parked

    def is_parked(self, run_id: str) -> bool:
        return self._parked.is_parked(self._root.resolve(), run_id)
