"""Identifies one durable handoff to a configured session worker."""

from dataclasses import dataclass

"""
solid-name: SessionLease
solid-category: model
solid-spec: [SPEC-080]
solid-description: Tracks the fencing token, process identity, occupancy, and receipt of a session delivery.
"""


@dataclass(frozen=True)
class SessionLease:
    lease_id: str
    delegation_id: str
    delivery: int
    phase: str
    deadline: float
    pid: int | None
    receipt: str | None
