"""Verifies the common response for an owner with outstanding delegation work."""

import math

"""
solid-name: DelegationWaitingAssertions
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Verifies the waiting response and advertised polling delay for active delegation work.
"""


class DelegationWaitingAssertions:
    def __init__(self, *, require_polling_interval: bool = False) -> None:
        self._require_polling_interval = require_polling_interval

    def check(self, response: dict, outstanding: int) -> None:
        assert response.get("error") is None, response
        assert response["status"] == "waiting", response
        assert response.get("steps", []) == []
        assert response["wait"]["outstanding"] == outstanding
        if self._require_polling_interval:
            interval = response["wait"]["retry_after_seconds"]
            assert math.isfinite(interval) and interval > 0
