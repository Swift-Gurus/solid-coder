"""Drives the completion join for the generic delegation batch."""

from parallel_delegation.generic_delegation_acknowledgement import (
    GenericDelegationAcknowledgement,
)
from parallel_delegation.generic_delegation_records import GenericDelegationRecords
from parallel_delegation.waiting_assertions import DelegationWaitingAssertions

"""
solid-name: GenericDelegationJoin
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Drives completion in reverse order and verifies the owner waits for outstanding children.
"""


class GenericDelegationJoin:
    def __init__(
        self,
        waiting: DelegationWaitingAssertions,
        records: GenericDelegationRecords,
        acknowledgement: GenericDelegationAcknowledgement,
    ) -> None:
        self.waiting = waiting
        self.records = records
        self.acknowledgement = acknowledgement

    def drive_join(self, parent, run_id, ready, batch, children, finish):
        self.waiting.check(ready, outstanding=2)
        finish(children["delivery-plan"])
        self.waiting.check(parent.next(run_id), outstanding=1)
        finish(children["invoice-total"])
        released = parent.next(run_id)
        self.acknowledgement.check(released)
        self.records.assert_finalization(
            parent, run_id, parent.next(run_id, batch.submissions(released)), batch
        )
