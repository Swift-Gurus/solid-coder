from typing import Protocol

from harness.delegation.delegation_driver_store import DelegationDriverRecording
from harness.delegation.delegation_state_reader import DelegationStateReading
from harness.run.active_run_location import ActiveRunLocation
from harness.run.runs_base_dir_resolving import RunsBaseDirResolving

"""
solid-name: DelegationDriverAdopting
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for associating the current session with an isolated delegation owner it advances.
"""


class DelegationDriverAdopting(Protocol):
    def adopt(
        self, owner: ActiveRunLocation, pending_admission: bool = False
    ) -> None: ...


"""
solid-name: DelegationDriverAdoption
solid-category: service
solid-spec: [SPEC-080]
solid-description: Records the current driver of an isolated workflow with active delegation.
"""


class DelegationDriverAdoption(DelegationDriverAdopting):
    def __init__(
        self,
        root: RunsBaseDirResolving,
        drivers: DelegationDriverRecording,
        delegations: DelegationStateReading,
    ) -> None:
        self._root = root
        self._drivers = drivers
        self._delegations = delegations

    def adopt(self, owner: ActiveRunLocation, pending_admission: bool = False) -> None:
        if owner.run_dir.parent.resolve() != self._root.resolve().resolve() and (
            pending_admission or self._delegations.read(owner.run_id).outstanding
        ):
            self._drivers.record(owner.run_id)
