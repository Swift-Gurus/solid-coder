"""Answers rule analysis steps from scenario expectations."""

from harness.flow.flow_start_result import FlowStartResult
from harness.run.flow_run_orchestrating import FlowRunOrchestrating

from testSupport.workflows.review.expectations.rule_analysis_expectation import (
    RuleAnalysisExpectation,
)
from testSupport.workflows.review.validation.rule_analysis_advancing import (
    RuleAnalysisAdvancing,
)
from testSupport.workflows.review.validation.rule_workflow_checkpoint import (
    RuleWorkflowCheckpoint,
)

"""
solid-name: RuleScenarioAnalysisAdvancer
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Advances a started rule workflow through its analysis steps using the replies listed in its validation scenario.
"""


class RuleScenarioAnalysisAdvancer(RuleAnalysisAdvancing):
    def __init__(
        self,
        orchestrator: FlowRunOrchestrating,
        analysis: list[RuleAnalysisExpectation],
    ) -> None:
        self._orchestrator = orchestrator
        self._analysis = analysis

    def advance_through_analysis(
        self, started: FlowStartResult
    ) -> RuleWorkflowCheckpoint:
        current = started
        prompts = [step.prompt for step in current.steps]
        step_ids = [step.step_id for step in current.steps]
        for expectation in self._analysis:
            step = next(
                ready_step
                for ready_step in current.steps
                if ready_step.step_id == expectation.step_id
            )
            current = self._orchestrator.flow_next(
                {
                    step.instance_id: expectation.output,
                }
            )
            prompts.extend(ready_step.prompt for ready_step in current.steps)
            step_ids.extend(ready_step.step_id for ready_step in current.steps)
        return RuleWorkflowCheckpoint(
            run_id=started.run_id,
            result=current,
            prompts=prompts,
            step_ids=step_ids,
        )
