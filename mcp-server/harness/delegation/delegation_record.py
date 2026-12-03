"""Stores a delegation and its attempt within the owning run."""

from dataclasses import dataclass

from harness.delegation.delegation_attempt import DelegationAttempt
from harness.delegation.workflow_delegation_assignment import (
    WorkflowDelegationAssignment,
)

"""
solid-name: DelegationRecord
solid-category: model
solid-spec: [SPEC-080]
solid-description: Links a persisted workflow assignment and its attempt to the project-local owner directory.
"""


@dataclass(frozen=True)
class DelegationRecord:
    assignment: WorkflowDelegationAssignment
    owner_path: str
    attempt: DelegationAttempt
