"""Reads the initial offer and initialization text through a native MCP client."""

from parallel_delegation.linked_flow_process import LinkedFlowProcess

"""
solid-name: InitialNativeFrontierFixture
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Captures the initialized workflow client's first native offer and local instructions.
"""


class InitialNativeFrontierFixture:
    def __init__(self, parent: LinkedFlowProcess) -> None:
        self._parent = parent

    def start(self) -> str:
        result = self._parent.exchange(
            "flow_start", {"flow": "acceptance-review-parent", "isolated": True}
        )["result"]
        assert not result.get("isError"), result
        return result["content"][0]["text"]

    def initialization_instructions(self) -> str:
        return self._parent.request("initialize", {})["result"]["instructions"]
