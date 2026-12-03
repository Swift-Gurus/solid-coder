from collections.abc import Callable
from pathlib import Path

from harness.delegation.delegation_reading import DelegationReading
from harness.delegation.delegation_retry_policy import DELEGATION_MAX_ATTEMPTS
from harness.delegation.persistence.delegation_failure_writer import (
    DelegationFailureWriting,
)

"""
solid-name: LinkedDelegationExhaustion
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Drives the retry generations of a single linked assignment to exhaustion.
"""


class LinkedDelegationExhaustion:
    def __init__(
        self, records: DelegationReading, failures: DelegationFailureWriting
    ) -> None:
        self._records = records
        self._failures = failures

    def exhaust(
        self,
        root: Path,
        call: Callable[[str, dict], dict],
        parent: str,
        offer: dict,
        *,
        reason: str,
    ) -> dict:
        stable_id = offer["delegation_id"]
        attempt = offer
        result = {}
        for generation in range(1, DELEGATION_MAX_ATTEMPTS + 1):
            assert self._failures.failed(root, attempt["delegation_id"], reason)
            result = call("flow_next", {"run_id": parent})
            if generation < DELEGATION_MAX_ATTEMPTS:
                retry = next(
                    record
                    for record in self._records.owned_by(root, parent)
                    if record.assignment.assignment_id == stable_id
                )
                attempt = {**offer, "delegation_id": retry.attempt.delegation_id}
        return result
