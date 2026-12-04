"""Closes delegated workflows when their active owner is explicitly cleared."""

from typing import Protocol

from harness.delegation.delegation_audit_projector import DelegationAuditProjecting
from harness.delegation.delegation_history_reading import DelegationHistoryReading
from harness.delegation.delegation_owner_closing import DelegationOwnerClosing
from harness.delegation.delegation_owner_closure import DelegationOwnerClosure
from harness.delegation.delegation_state_reader import DelegationStateReading
from harness.project_context import ProjectDirectoryReading
from harness.run.active_run_location import ActiveRunLocation
from harness.run.event_appender import EventAppending
from harness.run.runs_base_dir_resolving import RunsBaseDirResolving
from harness.storage.run_locking import RunLocking

"""
solid-name: DelegationOwnerCancelling
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for cancelling an active owner's outstanding delegation tree before release.
"""


class DelegationOwnerCancelling(Protocol):
    def cancel(self, owner: ActiveRunLocation) -> None: ...


"""
solid-name: DelegationOwnerCanceller
solid-category: service
solid-spec: [SPEC-080]
solid-description: Durably fences the delegated subtree and projects cancellation before clearing an active run.
"""


class DelegationOwnerCanceller(DelegationOwnerCancelling):
    def __init__(
        self,
        root: RunsBaseDirResolving,
        state: DelegationStateReading,
        closures: DelegationOwnerClosing,
        history: DelegationHistoryReading,
        project: ProjectDirectoryReading,
        locks: RunLocking,
        audit: DelegationAuditProjecting,
        events: EventAppending,
    ) -> None:
        self._root = root
        self._state = state
        self._closures = closures
        self._history = history
        self._project = project
        self._locks = locks
        self._audit = audit
        self._events = events

    def cancel(self, owner: ActiveRunLocation) -> None:
        with self._locks.lock(owner.run_dir / ".run.lock"):
            state = self._state.read(owner.run_id)
            if not state.expanded or state.closure is not None:
                return
            root = self._root.resolve()
            reason = "The active workflow run was explicitly cleared"
            self._closures.close_owner(
                root, owner.run_id, DelegationOwnerClosure("cancelled", reason)
            )
            with self._locks.lock(owner.run_dir / ".delegation.lock"):
                self._audit.project(
                    owner,
                    root,
                    self._project.read(),
                    self._history.history(root, owner.run_id),
                )
            self._events.append(
                owner.events_path,
                "run_cancelled",
                {"run_id": owner.run_id, "reason": reason},
            )
