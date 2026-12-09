"""Defines joining of consecutive rule workflow checkpoints."""

from typing import Protocol

from testSupport.workflows.review.validation.rule_workflow_checkpoint import (
    RuleWorkflowCheckpoint,
)

"""
solid-name: RuleCheckpointCombining
solid-category: abstraction
solid-spec: [SPEC-083]
solid-description: Contract for joining the prompts and steps of two consecutive rule workflow checkpoints into one.
"""


class RuleCheckpointCombining(Protocol):
    def combine(
        self, first: RuleWorkflowCheckpoint, second: RuleWorkflowCheckpoint
    ) -> RuleWorkflowCheckpoint: ...
