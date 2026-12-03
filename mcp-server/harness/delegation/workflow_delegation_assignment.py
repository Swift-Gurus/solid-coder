"""Defines the durable ownership of a delegated workflow invocation."""

from dataclasses import dataclass

from harness.delegation.workflow_invocation import WorkflowInvocation

"""
solid-name: WorkflowDelegationAssignment
solid-category: model
solid-spec: [SPEC-080]
solid-description: Associates one prepared workflow invocation with its stable assignment identifier and immediate owner in a project.
"""


@dataclass(frozen=True)
class WorkflowDelegationAssignment:
    assignment_id: str
    project_identity: str
    parent_run_id: str
    invocation: WorkflowInvocation
