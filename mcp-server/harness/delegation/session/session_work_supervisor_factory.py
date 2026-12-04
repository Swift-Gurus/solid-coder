"""Composes the supervision pass shared by in-process and detached dispatch."""

from collections.abc import Callable

from harness.delegation.delegation_failure_handler import DelegationFailureHandling
from harness.delegation.delegation_reading import DelegationReading
from harness.delegation.delegation_retry_policy import DelegationRetrying
from harness.delegation.delegation_run_paths import DelegationRunPathResolving
from harness.delegation.delegation_settlement import DelegationSettling
from harness.delegation.session.reserved_session_dispatch import ReservedSessionDispatch
from harness.delegation.session.session_lease_reading import SessionLeaseReading
from harness.delegation.session.session_lease_reaper import SessionLeaseReaper
from harness.delegation.session.session_lease_writing import SessionLeaseWriting
from harness.delegation.session.session_owner_settlement import SessionOwnerSettlement
from harness.delegation.session.session_receipt_recovery import SessionReceiptRecovery
from harness.delegation.session.session_scheduling import SessionScheduling
from harness.delegation.session.session_work_reading import SessionWorkReading
from harness.delegation.session.session_work_supervisor import SessionWorkSupervisor
from harness.delegation.session.session_worker_launching import SessionWorkerLaunching
from harness.delegation.session.session_worker_scheduler import SessionWorkerScheduler

"""
solid-name: SessionWorkSupervisorFactory
solid-category: factory
solid-spec: [SPEC-080]
solid-description: Provides supervision for delegated session work.
"""


class SessionWorkSupervisorFactory:
    def make(
        self,
        *,
        work: SessionWorkReading,
        records: DelegationReading,
        reads: SessionLeaseReading,
        writes: SessionLeaseWriting,
        scheduling: SessionScheduling,
        launcher: SessionWorkerLaunching,
        settlement: DelegationSettling,
        failures: DelegationFailureHandling,
        retry: DelegationRetrying,
        paths: DelegationRunPathResolving,
        clock: Callable[[], float],
        live: Callable[[int], bool],
        capacity: int,
    ) -> SessionWorkSupervisor:
        owners = SessionOwnerSettlement(work, settlement, paths, retry)
        reaper = SessionLeaseReaper(reads, writes, clock, live)
        receipts = SessionReceiptRecovery(reads, records, owners, failures)
        dispatch = ReservedSessionDispatch(
            scheduling, writes, launcher, failures, capacity
        )
        scheduler = SessionWorkerScheduler(work, receipts, dispatch)
        return SessionWorkSupervisor(work, reads, owners, reaper, scheduler)
