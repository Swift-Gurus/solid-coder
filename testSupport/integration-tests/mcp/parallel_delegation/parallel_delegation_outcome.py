"""Verifies workflow completion and the published review result."""

from parallel_delegation.review_script import DelegationReviewScript

"""
solid-name: ParallelDelegationOutcome
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Verifies terminal child status and parity of the published review results.
"""


class ParallelDelegationOutcome:
    def __init__(self, script: DelegationReviewScript) -> None:
        self.script = script

    def assert_parity(self, joined, expected):
        assert joined.get("error") is None, joined
        assert [step["step_id"] for step in joined["steps"]] == ["summarize"]
        rendered = self.script.prompt_value(
            joined["steps"][0]["prompt"], "Published results"
        )
        assert rendered == expected
