"""Identifies the canonical workflow selected for a delegated include."""

from harness.delegation.worker_mode import WorkerMode
from harness.workflow.workflow_execution_mode import WorkflowExecutionMode
from pydantic import BaseModel, ConfigDict

"""
solid-name: WorkflowDelegationTarget
solid-category: model
solid-spec: [SPEC-080]
solid-description: Preserves a delegated include's exact workflow source, worker mode, execution override, and include ancestry.
"""


class WorkflowDelegationTarget(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    flow: str
    source_path: str
    workflow_id: str | None
    worker_mode: WorkerMode
    ancestor_identities: tuple[str, ...]
    ancestor_labels: tuple[str, ...]
    execution_override: WorkflowExecutionMode | None = None

    def with_execution_override(
        self, execution: WorkflowExecutionMode
    ) -> "WorkflowDelegationTarget":
        return self.model_copy(update={"execution_override": execution})
