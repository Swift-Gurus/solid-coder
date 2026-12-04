"""Verifies independent owner work is ready when children are offered."""

"""
solid-name: ParallelDelegationReadiness
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Verifies the independent owner step remains ready during native delegation.
"""


class ParallelDelegationReadiness:
    def check(self, ready):
        assert ready.get("error") is None, ready
        assert [step["step_id"] for step in ready["steps"]] == ["prepare_summary"]
