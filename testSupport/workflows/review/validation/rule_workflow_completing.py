"""Defines completion of a rule workflow after its analysis steps."""

from typing import Protocol

from testSupport.workflows.review.validation.rule_workflow_checkpoint import (
    RuleWorkflowCheckpoint,
)

"""
solid-name: RuleWorkflowCompleting
solid-category: abstraction
solid-spec: [SPEC-083]
solid-description: Contract for answering the remaining ready steps of a rule workflow until it completes.
"""


class RuleWorkflowCompleting(Protocol):
    def finish_ready(
        self, current, run_id: str, is_exception: bool
    ) -> RuleWorkflowCheckpoint: ...
