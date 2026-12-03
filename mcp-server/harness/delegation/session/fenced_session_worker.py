"""Validates a worker handoff before delivery."""

from pathlib import Path

from harness.delegation.delegation_reading import DelegationReading
from harness.delegation.session.linked_session_delivering import LinkedSessionDelivering
from harness.delegation.session.session_lease_reading import SessionLeaseReading

"""
solid-name: FencedSessionWorker
solid-category: service
solid-spec: [SPEC-080]
solid-description: Delivers a session only for its current lease and owning project.
"""


class FencedSessionWorker:
    def __init__(
        self,
        records: DelegationReading,
        leases: SessionLeaseReading,
        delivery: LinkedSessionDelivering,
    ) -> None:
        self._records = records
        self._leases = leases
        self._delivery = delivery

    def work(
        self, root: Path, project: Path, delegation_id: str, lease_id: str
    ) -> None:
        record = self._records.by_token(root, delegation_id)
        lease = self._leases.latest(root, delegation_id)
        if (
            record is None
            or lease is None
            or lease.lease_id != lease_id
            or record.assignment.project_identity != str(project)
        ):
            return
        self._delivery.deliver(root, project, record, lease)
