"""Defines an inline workflow group entry."""

from __future__ import annotations

from harness.include.workflow_include_entry import WorkflowIncludeEntry
from harness.step.step_declaration import StepDeclaration
from harness.workflow.uses_workflow_entry import UsesWorkflowEntry
from pydantic import BaseModel, ConfigDict

"""
solid-name: InlineWorkflowGroup
solid-category: model
solid-spec: [SPEC-027]
solid-description: Represents a named inline group containing typed workflow entries.
"""


class InlineWorkflowGroup(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    group: str
    steps: list[
        StepDeclaration | WorkflowIncludeEntry | UsesWorkflowEntry | InlineWorkflowGroup
    ]
