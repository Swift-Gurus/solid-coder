"""Dispatches session attempts cleared for launch."""

from pathlib import Path
from typing import Protocol

from harness.delegation.session.reserved_session_dispatch import (
    ReservedSessionDispatching,
)
from harness.delegation.session.session_receipt_recovery import SessionReceiptRecovering
from harness.delegation.session.session_work_reading import SessionWorkReading

"""
solid-name: SessionWorkerScheduling
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for dispatching eligible session workers within project capacity.
"""


class SessionWorkerScheduling(Protocol):
    def dispatch(self, root: Path, project: Path) -> None: ...


"""
solid-name: SessionWorkerScheduler
solid-category: service
solid-spec: [SPEC-080]
solid-description: Dispatches eligible session work after authoritative receipt recovery.
"""


class SessionWorkerScheduler(SessionWorkerScheduling):
    def __init__(
        self,
        work: SessionWorkReading,
        receipts: SessionReceiptRecovering,
        dispatch: ReservedSessionDispatching,
    ) -> None:
        self._work = work
        self._receipts = receipts
        self._dispatch = dispatch

    def dispatch(self, root: Path, project: Path) -> None:
        for record in self._work.sessions(root):
            ready = self._receipts.ready(root, project, record)
            if ready is not None:
                self._dispatch.launch(root, project, ready)
