"""Drives waiting and reconciliation through the workflow owner."""

from parallel_delegation.waiting_assertions import DelegationWaitingAssertions

"""
solid-name: ParallelDelegationPolling
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Verifies waiting responses and polls an active owner until its delegated results reconcile.
"""


class ParallelDelegationPolling:
    def __init__(self, waiting: DelegationWaitingAssertions) -> None:
        self.waiting = waiting

    def assert_poll_preserves_turn(self, parent, run_id, outstanding, audit):
        before = parent.status(run_id)["turn_count"]
        attempts = audit.attempt_events()
        for _ in range(3):
            self.waiting.check(parent.next(run_id), outstanding)
        assert parent.status(run_id)["turn_count"] == before
        assert audit.attempt_events() == attempts
