from collections.abc import Callable
from typing import Protocol

"""
solid-name: LinkedParentProgressing
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for admitting and acknowledging linked workflow attempts.
"""


class LinkedParentProgressing(Protocol):
    def admit(self) -> tuple[str, list[dict]]: ...

    def acknowledge(self, parent_id: str) -> dict: ...

    def start_outer(self) -> str: ...


"""
solid-name: LinkedParentExecution
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Drives a linked workflow owner through admission and acknowledgement.
"""


class LinkedParentExecution(LinkedParentProgressing):
    def __init__(
        self,
        call: Callable[[str, dict], dict],
        prepared: dict,
        isolated: bool,
        *,
        parallel_group: bool = False,
    ) -> None:
        self._call = call
        self._prepared = prepared
        self._isolated = isolated
        self._parallel_group = parallel_group

    def admit(self) -> tuple[str, list[dict]]:
        started = self._call(
            "flow_start",
            {"flow": "acceptance-review-parent", "isolated": self._isolated},
        )
        parent_id = started["run_id"]
        submitted = self._call(
            "flow_next",
            {
                **({"run_id": parent_id} if self._isolated else {}),
                "outputs": {started["steps"][0]["instance_id"]: self._prepared},
            },
        )
        expected = [] if self._parallel_group else ["prepare_summary"]
        assert [step["step_id"] for step in submitted.get("steps", [])] == expected
        return parent_id, [
            offer["arguments"] for offer in submitted.get("delegations", [])
        ]

    def acknowledge(self, parent_id: str) -> dict:
        current = self._call("flow_next", {"run_id": parent_id})
        return self._call(
            "flow_next",
            {
                "run_id": parent_id,
                "outputs": {current["steps"][0]["instance_id"]: {"heading": "Review"}},
            },
        )

    def start_outer(self) -> str:
        started = self._call(
            "flow_start", {"flow": "acceptance-review-outer", "isolated": True}
        )
        run_id = started["run_id"]
        self._call(
            "flow_next",
            {
                "run_id": run_id,
                "outputs": {started["steps"][0]["instance_id"]: {"ready": True}},
            },
        )
        return run_id
