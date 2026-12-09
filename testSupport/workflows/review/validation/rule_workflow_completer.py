"""Completes a rule workflow with generated replies."""

from harness.run.flow_run_orchestrating import FlowRunOrchestrating

from testSupport.workflows.review.validation.rule_step_output_providing import (
    RuleStepOutputProviding,
)
from testSupport.workflows.review.validation.rule_workflow_checkpoint import (
    RuleWorkflowCheckpoint,
)
from testSupport.workflows.review.validation.rule_workflow_completing import (
    RuleWorkflowCompleting,
)

"""
solid-name: RuleWorkflowCompleter
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Answers the remaining ready steps of a rule workflow with generated metric and exception replies until the run is done.
"""


class RuleWorkflowCompleter(RuleWorkflowCompleting):
    def __init__(
        self,
        orchestrator: FlowRunOrchestrating,
        outputs: RuleStepOutputProviding,
    ) -> None:
        self._orchestrator = orchestrator
        self._outputs = outputs

    def finish_ready(
        self, current, run_id: str, is_exception: bool
    ) -> RuleWorkflowCheckpoint:
        prompts: list[str] = []
        step_ids: list[str] = []
        while current.steps:
            current = self._orchestrator.flow_next(
                {
                    step.instance_id: self._outputs.output_for(
                        step.step_id, is_exception
                    )
                    for step in current.steps
                }
            )
            prompts.extend(step.prompt for step in current.steps)
            step_ids.extend(step.step_id for step in current.steps)
        if current.status != "done":
            raise AssertionError(f"{current.status} != 'done': {current.error}")
        return RuleWorkflowCheckpoint(
            run_id=run_id,
            result=current,
            prompts=prompts,
            step_ids=step_ids,
        )
