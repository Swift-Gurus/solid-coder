"""Defines one prepared include invocation before it is assigned to a run."""

from dataclasses import dataclass

from harness.delegation.worker_mode import WorkerMode
from harness.delegation.workflow_delegation_target import WorkflowDelegationTarget

"""
solid-name: WorkflowInvocation
solid-category: model
solid-spec: [SPEC-080]
solid-description: Captures the resolved worker target, typed inputs, source identity, and output publication coordinates of one include invocation.
"""


@dataclass(frozen=True)
class WorkflowInvocation:
    target: WorkflowDelegationTarget
    include_coordinate: str
    instance_id: str
    source_order: int
    params: dict[str, object]
    item: object
    publication_scope: str | None

    @property
    def flow(self) -> str:
        return self.target.flow

    @property
    def worker_mode(self) -> WorkerMode:
        return self.target.worker_mode
