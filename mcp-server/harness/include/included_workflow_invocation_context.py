"""Carries the context shared by inline and delegated include invocations."""

from dataclasses import dataclass

from harness.workflow.workflow_context_values import WorkflowContextValues
from harness.workflow.workflow_run_context import WorkflowRunContext

"""
solid-name: IncludedWorkflowInvocationContext
solid-category: model
solid-spec: [SPEC-080]
solid-description: Carries the instance identity and typed context resolved at an include boundary.
"""


@dataclass(frozen=True)
class IncludedWorkflowInvocationContext:
    instance_id: str
    item_context: WorkflowRunContext
    inputs: WorkflowContextValues[object]
