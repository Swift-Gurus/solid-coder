"""Drives the generic batch inline for parity with delegated work."""

from parallel_delegation.generic_delegation_records import GenericDelegationRecords

"""
solid-name: GenericDelegationInline
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Drives the inline batch to verify discovery and result parity for generic workflows.
"""


class GenericDelegationInline:
    def __init__(self, records: GenericDelegationRecords) -> None:
        self.records = records

    def assert_inline_batch(self, parent, run_id, started, batch):
        ready = parent.next(run_id, batch.submissions(started))
        executed = {"prepare_batch"}
        for _ in range(5):
            assert ready.get("error") is None, ready
            if ready["status"] == "done":
                break
            assert ready["steps"], ready
            executed.update(
                step["step_id"].rsplit(".", 1)[-1] for step in ready["steps"]
            )
            ready = parent.next(run_id, batch.submissions(ready))
        assert ready["status"] == "done", ready
        assert executed == batch.outputs.keys()
