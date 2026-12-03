from enum import StrEnum

"""
solid-name: DelegationAttemptStatus
solid-category: model
solid-spec: [SPEC-080]
solid-description: Classifies durable delegation attempt states.
"""


class DelegationAttemptStatus(StrEnum):
    QUEUED = "queued"
    STARTED = "started"
    FAILED = "failed"
    CANCELLED = "cancelled"
    ACCEPTED = "accepted"
    SKIPPED = "skipped"


IN_FLIGHT_STATUSES = (DelegationAttemptStatus.QUEUED, DelegationAttemptStatus.STARTED)
PUBLISHED_STATUSES = (DelegationAttemptStatus.ACCEPTED, DelegationAttemptStatus.SKIPPED)
