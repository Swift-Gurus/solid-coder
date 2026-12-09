"""Starts a rule workflow from prepared workflow parameters."""

from harness.flow.flow_start_result import FlowStartResult
from harness.run.flow_run_orchestrating import FlowRunOrchestrating

from testSupport.workflows.review.validation.prepared_rule_review_unit import (
    PreparedRuleReviewUnit,
)
from testSupport.workflows.review.validation.rule_review_unit_fixture import (
    RuleReviewUnitFixture,
)
from testSupport.workflows.review.validation.rule_workflow_starting import (
    RuleWorkflowStarting,
)

"""
solid-name: ParametersRuleWorkflowStarter
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Starts a rule workflow with review unit parameters that were prepared from analyzed source before the run.
"""


class ParametersRuleWorkflowStarter(RuleWorkflowStarting):
    def __init__(
        self,
        orchestrator: FlowRunOrchestrating,
        workflow_id: str,
        prepared: PreparedRuleReviewUnit,
    ) -> None:
        self._orchestrator = orchestrator
        self._workflow_id = workflow_id
        self._prepared = prepared

    def fixture(self) -> RuleReviewUnitFixture:
        return self._prepared.unit

    def start(self) -> FlowStartResult:
        return self._orchestrator.flow_start(
            self._workflow_id, self._prepared.parameters
        )

    def start_for(self, source: str) -> FlowStartResult:
        return self.start()

    def parameters(self) -> dict:
        return self._prepared.parameters
