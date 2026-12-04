"""Verifies that a session child is terminal after its workflow has joined."""

"""
solid-name: ParallelChildCompletion
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Verifies terminal workflow status for a completed session child.
"""


class ParallelChildCompletion:
    def verify(self, child):
        assert child.endpoint.status(child.run_id)["status"] == "done"
