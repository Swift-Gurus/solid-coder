"""Defines running a rule workflow through analysis and completion."""

from typing import Protocol

from testSupport.workflows.review.validation.rule_workflow_checkpoint import (
    RuleWorkflowCheckpoint,
)

"""
solid-name: RuleWorkflowRunning
solid-category: abstraction
solid-spec: [SPEC-083]
solid-description: Contract for running a rule workflow through its analysis steps and on to completion while recording the prompts observed.
"""


class RuleWorkflowRunning(Protocol):
    def analyze(self) -> RuleWorkflowCheckpoint: ...

    def complete(self, is_exception: bool = False) -> RuleWorkflowCheckpoint: ...

    def finish(
        self, current, run_id: str, is_exception: bool = False
    ) -> RuleWorkflowCheckpoint: ...
