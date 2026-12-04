"""Runs non-serializable injected session transports outside the request thread."""

from pathlib import Path
from threading import Thread

from harness.delegation.delegation_record import DelegationRecord
from harness.delegation.session.linked_session_delivery import LinkedSessionDelivery
from harness.delegation.session.session_lease import SessionLease
from harness.delegation.session.session_worker_launching import SessionWorkerLaunching

"""
solid-name: InjectedSessionWorkerLauncher
solid-category: adapter
solid-spec: [SPEC-080]
solid-description: Drives an injected host with the same leased delivery protocol without serializing its in-memory transport.
"""


class InjectedSessionWorkerLauncher(SessionWorkerLaunching):
    def __init__(self, delivery: LinkedSessionDelivery) -> None:
        self._delivery = delivery

    def launch(
        self,
        root: Path,
        project: Path,
        record: DelegationRecord,
        lease: SessionLease,
    ) -> None:
        Thread(
            target=self._delivery.deliver,
            args=(root, project, record, lease),
            daemon=True,
        ).start()
