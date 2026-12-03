"""Waits for an owner to reconcile completed delegation results."""

import time

import pytest

"""
solid-name: ParallelDelegationJoin
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Waits for the delegated review owner to reconcile completed child runs.
"""


class ParallelDelegationJoin:
    def wait(self, parent, run_id):
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            current = parent.next(run_id)
            assert current.get("error") is None, current
            if current["status"] != "waiting":
                return current
            time.sleep(min(current["wait"]["retry_after_seconds"], 0.05))
        pytest.fail("The parent did not reconcile the completed child runs")
