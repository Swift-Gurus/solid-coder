"""Runs a rule workflow from analysis replies to completion."""

from testSupport.workflows.review.validation.rule_analysis_advancing import (
    RuleAnalysisAdvancing,
)
from testSupport.workflows.review.validation.rule_checkpoint_combining import (
    RuleCheckpointCombining,
)
from testSupport.workflows.review.validation.rule_workflow_checkpoint import (
    RuleWorkflowCheckpoint,
)
from testSupport.workflows.review.validation.rule_workflow_completing import (
    RuleWorkflowCompleting,
)
from testSupport.workflows.review.validation.rule_workflow_running import (
    RuleWorkflowRunning,
)
from testSupport.workflows.review.validation.rule_workflow_starting import (
    RuleWorkflowStarting,
)

"""
solid-name: RuleWorkflowRunner
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Starts a rule workflow, answers its analysis steps, and completes the remaining steps with generated replies.
"""


class RuleWorkflowRunner(RuleWorkflowRunning):
    def __init__(
        self,
        starter: RuleWorkflowStarting,
        analysis: RuleAnalysisAdvancing,
        completion: RuleWorkflowCompleting,
        combiner: RuleCheckpointCombining,
    ) -> None:
        self._starter = starter
        self._analysis = analysis
        self._completion = completion
        self._combiner = combiner

    def analyze(self) -> RuleWorkflowCheckpoint:
        return self._analysis.advance_through_analysis(self._starter.start())

    def complete(self, is_exception: bool = False) -> RuleWorkflowCheckpoint:
        analyzed = self._analysis.advance_through_analysis(self._starter.start())
        return self._combiner.combine(
            analyzed,
            self._completion.finish_ready(
                analyzed.result, analyzed.run_id, is_exception
            ),
        )

    def finish(
        self, current, run_id: str, is_exception: bool = False
    ) -> RuleWorkflowCheckpoint:
        return self._completion.finish_ready(current, run_id, is_exception)
