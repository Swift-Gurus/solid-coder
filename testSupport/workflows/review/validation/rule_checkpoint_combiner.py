"""Joins consecutive rule workflow checkpoints."""

from testSupport.workflows.review.validation.rule_checkpoint_combining import (
    RuleCheckpointCombining,
)
from testSupport.workflows.review.validation.rule_workflow_checkpoint import (
    RuleWorkflowCheckpoint,
)

"""
solid-name: RuleCheckpointCombiner
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Joins the prompts and step identifiers of two consecutive rule workflow checkpoints and keeps the later result.
"""


class RuleCheckpointCombiner(RuleCheckpointCombining):
    def combine(
        self, first: RuleWorkflowCheckpoint, second: RuleWorkflowCheckpoint
    ) -> RuleWorkflowCheckpoint:
        return RuleWorkflowCheckpoint(
            run_id=first.run_id,
            result=second.result,
            prompts=[*first.prompts, *second.prompts],
            step_ids=[*first.step_ids, *second.step_ids],
        )
