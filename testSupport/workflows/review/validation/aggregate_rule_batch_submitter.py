"""Submits scenario replies for an aggregate rule batch in one turn."""

from harness.flow.flow_next_result import FlowNextResult
from harness.flow.flow_stepping import FlowStepping

from testSupport.workflows.review.expectations.rule_analysis_expectation import (
    RuleAnalysisExpectation,
)
from testSupport.workflows.review.validation.rule_workflow_checkpoint import (
    RuleWorkflowCheckpoint,
)

"""
solid-name: AggregateRuleBatchSubmitter
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Submits a chosen set of scenario analysis replies for a started aggregate rule batch as one combined model submission.
"""


class AggregateRuleBatchSubmitter:
    def __init__(self, stepping: FlowStepping) -> None:
        self._stepping = stepping

    def submit(
        self,
        started: RuleWorkflowCheckpoint,
        analysis: list[RuleAnalysisExpectation],
    ) -> FlowNextResult:
        batch = started.result.steps[0].batch
        return self._stepping.flow_next(
            {
                batch.label: {
                    batch.workflow_alias: {
                        item.step_id: item.output for item in analysis
                    }
                }
            }
        )
