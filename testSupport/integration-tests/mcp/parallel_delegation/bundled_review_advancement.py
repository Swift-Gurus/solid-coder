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
    def __init__(self, format_outputs: Callable[[list[dict]], dict]) -> None:
        self._format_outputs = format_outputs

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
                    "outputs": self._format_outputs(current["steps"]),
                },
            )
        raise AssertionError(f"Review did not finish: {current}")
