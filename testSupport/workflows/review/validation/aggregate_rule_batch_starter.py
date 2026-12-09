"""Starts an aggregate batch that reviews one unit with a bundled rule."""

from harness.run.flow_run_orchestrating import FlowRunOrchestrating

from testSupport.workflows.review.validation.aggregate_rule_workflow_writer import (
    AggregateRuleWorkflowWriter,
)
from testSupport.workflows.review.validation.rule_workflow_checkpoint import (
    RuleWorkflowCheckpoint,
)

"""
solid-name: AggregateRuleBatchStarter
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Starts a wrapper run that places one bundled review rule in an aggregate batch for a named review unit and returns the issued batch steps.
"""


class AggregateRuleBatchStarter:
    def __init__(
        self,
        orchestrator: FlowRunOrchestrating,
        writer: AggregateRuleWorkflowWriter,
        rule_workflow_id: str,
        unit_name: str,
    ) -> None:
        self._orchestrator = orchestrator
        self._writer = writer
        self._rule_workflow_id = rule_workflow_id
        self._unit_name = unit_name

    def start(self) -> RuleWorkflowCheckpoint:
        initial = self._orchestrator.flow_start(
            str(self._writer.write(self._rule_workflow_id))
        )
        started = self._orchestrator.flow_next(
            {
                initial.steps[0].instance_id: {
                    "units": [{"target": {"name": self._unit_name}}],
                }
            }
        )
        return RuleWorkflowCheckpoint(
            run_id=initial.run_id,
            result=started,
            prompts=[step.prompt for step in started.steps],
            step_ids=[step.step_id for step in started.steps],
        )
