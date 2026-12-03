"""Commits ready workflow invocations and presents their issued subagent calls."""

from collections.abc import Callable
from typing import Protocol

from harness.delegation.delegation_admission_storing import DelegationAdmissionStoring
from harness.delegation.delegation_audit_projector import DelegationAuditProjecting
from harness.delegation.delegation_frontier_state import DelegationFrontierState
from harness.delegation.delegation_history_reading import DelegationHistoryReading
from harness.delegation.delegation_record import DelegationRecord
from harness.delegation.delegation_state_reader import DelegationStateReading
from harness.delegation.session.session_dispatch_signalling import (
    SessionDispatchSignalling,
)
from harness.delegation.subagent.subagent_dispatch_presenter import (
    SubagentDispatchPresenting,
)
from harness.project_context import ProjectDirectoryReading
from harness.run.active_run_location import ActiveRunLocation
from harness.run.run_snapshot import RunSnapshot
from harness.run.runs_base_dir_resolving import RunsBaseDirResolving
from harness.storage.run_locking import RunLocking

"""
solid-name: DelegationFrontierAdvancing
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for admitting ready includes and presenting the available worker calls for a run.
"""


class DelegationFrontierAdvancing(Protocol):
    def advance(
        self,
        owner: ActiveRunLocation,
        snapshot: RunSnapshot,
    ) -> DelegationFrontierState: ...


"""
solid-name: DelegationFrontier
solid-category: service
solid-spec: [SPEC-080]
solid-description: Advances a run's ready delegations and exposes pending worker calls.
"""


class DelegationFrontier(DelegationFrontierAdvancing):
    def __init__(
        self,
        root: RunsBaseDirResolving,
        project: ProjectDirectoryReading,
        admissions: DelegationAdmissionStoring,
        audit: DelegationAuditProjecting,
        locks: RunLocking,
        history: DelegationHistoryReading,
        subagents: SubagentDispatchPresenting,
        state: DelegationStateReading,
        is_session_work: Callable[[DelegationRecord], bool],
        sessions: SessionDispatchSignalling | None = None,
    ) -> None:
        self._root = root
        self._project = project
        self._admissions = admissions
        self._audit = audit
        self._locks = locks
        self._history = history
        self._subagents = subagents
        self._state = state
        self._is_session_work = is_session_work
        self._sessions = sessions

    def advance(
        self,
        owner: ActiveRunLocation,
        snapshot: RunSnapshot,
    ) -> DelegationFrontierState:
        parallel_group = snapshot.parallel_group
        aliases = [
            group.alias
            for group in snapshot.flow_def.alias_groups
            if group.delegation is not None
            and group.alias not in snapshot.withheld_delegations
            and (
                parallel_group is None
                or group.alias in parallel_group.delegation_aliases
            )
        ]
        condition = snapshot.run_state.workflow_condition_decision
        if (
            not aliases
            or snapshot.run_state.status != "in_progress"
            or condition is not None
            and not condition.matched
        ):
            return DelegationFrontierState()
        root = self._root.resolve()
        project = self._project.read()
        with self._locks.lock(owner.run_dir / ".delegation.lock"):
            records = self._admissions.admit(
                root, str(project.resolve()), owner, aliases, snapshot.invocations
            )
            calls = self._subagents.present(root, owner.run_id, records)
            self._audit.project(
                owner, root, project, self._history.history(root, owner.run_id)
            )
        outstanding = [
            record
            for record in records
            if record.attempt.status in {"queued", "started"}
        ]
        if self._sessions is not None and any(
            self._is_session_work(record) for record in outstanding
        ):
            self._sessions.wake(root, project)
        return DelegationFrontierState(
            outstanding=self._state.read(owner.run_id).outstanding,
            calls=calls,
        )
