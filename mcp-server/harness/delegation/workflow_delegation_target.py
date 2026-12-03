"""Identifies the canonical workflow selected for a delegated include."""

from harness.delegation.worker_mode import WorkerMode
from pydantic import BaseModel, ConfigDict

"""
solid-name: WorkflowDelegationTarget
solid-category: model
solid-spec: [SPEC-080]
solid-description: Preserves a delegated include's exact workflow source, worker mode, and include ancestry.
"""


class WorkflowDelegationTarget(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    flow: str
    source_path: str
    workflow_id: str | None
    worker_mode: WorkerMode
    ancestor_identities: tuple[str, ...]
    ancestor_labels: tuple[str, ...]
