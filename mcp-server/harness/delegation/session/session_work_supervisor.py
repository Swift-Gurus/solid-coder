"""Replays session leases and replenishes project capacity independently of MCP callers."""

from collections.abc import Callable
from pathlib import Path

from harness.delegation.delegation_attempt_policy import DelegationAttemptResolving
from harness.delegation.delegation_run_paths import DelegationRunPaths
from harness.delegation.delegation_settlement import DelegationSettling
from harness.delegation.delegation_transition_writing import DelegationTransitionWriting
from harness.delegation.session.session_lease_reading import SessionLeaseReading
from harness.delegation.session.session_lease_writing import SessionLeaseWriting
from harness.delegation.session.session_scheduling import SessionScheduling
from harness.delegation.session.session_work_reading import SessionWorkReading
from harness.delegation.session.session_worker_launching import SessionWorkerLaunching

_MAX_TRANSPORT_DELIVERIES = 3

"""
solid-name: SessionWorkSupervisor
solid-category: service
solid-spec: [SPEC-080]
solid-description: Reconciles worker receipts and liveness before reoffering an attempt or admitting the next queued session.
"""


class SessionWorkSupervisor:
    def __init__(
        self,
        work: SessionWorkReading,
        reads: SessionLeaseReading,
        writes: SessionLeaseWriting,
        scheduling: SessionScheduling,
        launcher: SessionWorkerLaunching,
        settlement: DelegationSettling,
        transitions: DelegationTransitionWriting,
        attempts: DelegationAttemptResolving,
        paths: DelegationRunPaths,
        clock: Callable[[], float],
        live: Callable[[int], bool],
        capacity: int,
    ) -> None:
        self._work = work
        self._reads = reads
        self._writes = writes
        self._scheduling = scheduling
        self._launcher = launcher
        self._settlement = settlement
        self._transitions = transitions
        self._attempts = attempts
        self._paths = paths
        self._clock = clock
        self._live = live
        self._capacity = capacity

    def advance(self, root: Path, project: Path) -> bool:
        records = self._work.active_sessions(root)
        reconciled = set()
        for record in records:
            owner_id = record.assignment.parent_run_id
            if owner_id in reconciled:
                continue
            owner = self._paths.owner(root, record, project)
            self._settlement.reconcile(owner_id, str(owner / "events.jsonl"), True)
            reconciled.add(owner_id)
        for lease in self._reads.active(root):
            if lease.phase == "reserved" and self._clock() >= lease.deadline:
                self._writes.finish(
                    root, lease.lease_id, "Worker did not register its handoff"
                )
            elif lease.pid is not None and not self._live(lease.pid):
                self._writes.finish(
                    root, lease.lease_id, "Worker exited before recording its receipt"
                )

        for record in self._work.active_sessions(root):
            attempt = record.attempt
            latest = self._reads.latest(root, attempt.delegation_id)
            if latest is not None and latest.phase == "finished":
                owner = self._paths.owner(root, record, project)
                self._settlement.reconcile(
                    record.assignment.parent_run_id, str(owner / "events.jsonl"), True
                )
                current = next(
                    (
                        entry
                        for entry in self._work.active_sessions(root)
                        if entry.attempt.delegation_id == attempt.delegation_id
                    ),
                    None,
                )
                if current is None:
                    continue
                attempt = current.attempt
            if (
                latest is not None
                and latest.phase == "finished"
                and latest.delivery >= _MAX_TRANSPORT_DELIVERIES
            ):
                if attempt.status == "started":
                    continue
                message = (
                    latest.receipt
                    or "Worker transport returned before the child workflow reached a terminal state"
                )
                if self._transitions.failed(
                    root, attempt.delegation_id, message
                ) and self._attempts.permits_retry(record):
                    self._transitions.retry(root, attempt.delegation_id)
                continue
            lease = self._scheduling.reserve(
                root, attempt.delegation_id, self._capacity
            )
            if lease is not None:
                try:
                    self._launcher.launch(root, project, record, lease)
                except OSError as error:
                    reason = f"Could not start session worker: {error}"
                    self._writes.finish(root, lease.lease_id, reason)
                    if self._transitions.failed(
                        root, attempt.delegation_id, reason
                    ) and self._attempts.permits_retry(record):
                        self._transitions.retry(root, attempt.delegation_id)
        return bool(self._work.active_sessions(root) or self._reads.active(root))
