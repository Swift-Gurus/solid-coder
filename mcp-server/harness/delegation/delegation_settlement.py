"""Reconciles authoritative linked outcomes without holding the owner transition lock."""

from collections.abc import Callable
from pathlib import Path
from typing import Protocol

from harness.delegation.delegated_child_result_reader import DelegatedChildResultReading
from harness.delegation.delegation_attempt_policy import DelegationAttemptResolving
from harness.delegation.delegation_expansions_reading import DelegationExpansionsReading
from harness.delegation.delegation_owner_closing import DelegationOwnerClosing
from harness.delegation.delegation_owner_closure import DelegationOwnerClosure
from harness.delegation.delegation_publication_writing import (
    DelegationPublicationWriting,
)
from harness.delegation.delegation_reading import DelegationReading
from harness.delegation.delegation_record import DelegationRecord
from harness.delegation.delegation_run_paths import DelegationRunPaths
from harness.delegation.delegation_transition_writing import DelegationTransitionWriting
from harness.project_context import ProjectDirectoryReading
from harness.run.event_replaying import EventReplaying
from harness.run.runs_base_dir_resolving import RunsBaseDirResolving

"""
solid-name: DelegationSettling
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for reconciling current children and respecting the owning workflow's elapsed deadline.
"""


class DelegationSettling(Protocol):
    def reconcile(self, run_id: str, events_path: str, may_delegate: bool) -> None: ...


"""
solid-name: DelegationSettlement
solid-category: service
solid-spec: [SPEC-080]
solid-description: Accepts only authoritative child results and advances each retry or expiry independently.
"""


class DelegationSettlement(DelegationSettling):
    def __init__(
        self,
        root: RunsBaseDirResolving,
        project: ProjectDirectoryReading,
        reader: DelegationReading,
        expansions: DelegationExpansionsReading,
        transitions: DelegationTransitionWriting,
        publication: DelegationPublicationWriting,
        closures: DelegationOwnerClosing,
        paths: DelegationRunPaths,
        results: DelegatedChildResultReading,
        attempts: DelegationAttemptResolving,
        replay: EventReplaying,
        clock: Callable[[], float],
        parent_timeout: float,
    ) -> None:
        self._root = root
        self._project = project
        self._reader = reader
        self._expansions = expansions
        self._transitions = transitions
        self._publication = publication
        self._closures = closures
        self._paths = paths
        self._results = results
        self._attempts = attempts
        self._replay = replay
        self._clock = clock
        self._parent_timeout = parent_timeout

    def reconcile(self, run_id: str, events_path: str, may_delegate: bool) -> None:
        root = self._root.resolve()
        records = self._reader.owned_by(root, run_id)
        if (not records and not may_delegate) or self._expansions.closure(
            root, run_id
        ) is not None:
            return
        state = self._replay.replay(events_path)
        if state.status != "in_progress":
            return
        if (
            state.started_at is not None
            and self._clock() >= state.started_at + self._parent_timeout
        ):
            self._closures.close_owner(
                root,
                run_id,
                DelegationOwnerClosure("timed_out", "Parent workflow deadline elapsed"),
            )
            return
        project = self._project.read()
        for record in records:
            self._settle(root, project, record)

    def _settle(self, root: Path, project: Path, record: DelegationRecord) -> None:
        attempt = record.attempt
        token = attempt.delegation_id
        if attempt.status == "failed":
            if self._attempts.permits_retry(record):
                self._transitions.retry(root, token)
            return
        if attempt.status not in {"queued", "started"}:
            return
        failure = None
        if attempt.status == "started":
            result = self._results.read(
                record, self._paths.child(root, record, project)
            )
            if result.terminal and result.failure is None:
                self._publication.accept(
                    root, token, attempt.child_run_id, result.result, result.review
                )
                return
            failure = result.failure
        failure = failure or self._attempts.expiry_reason(record)
        if (
            failure is not None
            and self._transitions.failed(root, token, failure)
            and self._attempts.permits_retry(record)
        ):
            self._transitions.retry(root, token)
