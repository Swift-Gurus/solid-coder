"""Advances a bundled review using deterministic model submissions."""

from collections.abc import Callable

from parallel_delegation.linked_flow_process import LinkedFlowProcess

"""
solid-name: BundledReviewAdvancement
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Completes a bundled review by submitting deterministic model outputs for its ready steps.
"""


class BundledReviewAdvancement:
    def __init__(self, submission: Callable[[str], dict]) -> None:
        self._submission = submission

    def drive(self, endpoint: LinkedFlowProcess, started: dict) -> None:
        current = started
        for _ in range(12):
            if current["status"] == "done":
                return
            assert current["steps"], current
            current = endpoint.call(
                "flow_next",
                {
                    "run_id": started["run_id"],
                    "outputs": {
                        step["instance_id"]: self._submission(step["step_id"])
                        for step in current["steps"]
                    },
                },
            )
        raise AssertionError(f"Review did not finish: {current}")
