"""Holds real linked subagents open at two levels of delegation."""

from pathlib import Path

import yaml
from parallel_delegation.delegation_test_clock import DelegationTestClock
from parallel_delegation.mcp_endpoint import DelegationMcpEndpoint
from parallel_delegation.project_fixture import DelegationProjectFixture

"""
solid-name: NestedDelegationLifecycleFixture
solid-category: test-support
solid-spec: [SPEC-080]
solid-description: Starts an outer workflow, a linked coordinator, and a held grandchild against one persistent project.
"""


class NestedDelegationLifecycleFixture:
    def __init__(self, directory: Path) -> None:
        self.clock = DelegationTestClock()
        self.project = DelegationProjectFixture(
            directory, "subagent", parallel_group=True, nested=True
        )
        self.root = self.project.runs.parent
        workflow = directory / "workflows/outer/workflow.yaml"
        document = yaml.safe_load(workflow.read_text())
        document["steps"][1]["delegate"] = "subagent"
        workflow.write_text(yaml.safe_dump(document, sort_keys=False))
        self.outer = DelegationMcpEndpoint(directory, "outer", clock=self.clock)
        self.coordinator = DelegationMcpEndpoint(
            directory, "coordinator", clock=self.clock
        )
        self.grandchild = DelegationMcpEndpoint(
            directory, "grandchild", clock=self.clock
        )

    def start(self) -> tuple[str, str, str, dict]:
        outer = self.outer.call(
            "flow_start", {"flow": "acceptance-review-outer", "isolated": True}
        )
        outer_id = outer["run_id"]
        outer_ready = self.outer.next(
            outer_id, {outer["steps"][0]["instance_id"]: {"ready": True}}
        )
        coordinator = self.coordinator.call(
            "flow_start", outer_ready["delegations"][0]["arguments"]
        )
        coordinator_id = coordinator["run_id"]
        prefix = self.coordinator.next(
            coordinator_id,
            {coordinator["steps"][0]["instance_id"]: self.project.prepared},
        )
        grandchild = self.grandchild.call(
            "flow_start", prefix["delegations"][0]["arguments"]
        )
        return (
            outer_id,
            coordinator_id,
            grandchild["run_id"],
            {grandchild["steps"][0]["instance_id"]: {"finding": "Late submission"}},
        )
