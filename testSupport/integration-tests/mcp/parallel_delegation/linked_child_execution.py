from collections.abc import Callable
from typing import Protocol

"""
solid-name: LinkedChildCompleting
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for completing a linked child in its own process.
"""


class LinkedChildCompleting(Protocol):
    def complete_child(self, offer: dict, *, finding: str = "Observed") -> str: ...


"""
solid-name: LinkedChildExecution
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Executes the linked child workflow in an independent MCP process.
"""


class LinkedChildExecution(LinkedChildCompleting):
    def __init__(self, call: Callable[[str, dict], dict]) -> None:
        self._call = call

    def complete_child(self, offer: dict, *, finding: str = "Observed") -> str:
        return self.complete_started(self._call("flow_start", offer), finding=finding)

    def complete_started(self, started: dict, *, finding: str = "Observed") -> str:
        run_id = started["run_id"]
        next_step = self._call(
            "flow_next",
            {
                "run_id": run_id,
                "outputs": {started["steps"][0]["instance_id"]: {"finding": finding}},
            },
        )
        finished = self._call(
            "flow_next",
            {
                "run_id": run_id,
                "outputs": {next_step["steps"][0]["instance_id"]: {"accepted": True}},
            },
        )
        assert finished["status"] == "done"
        return run_id
