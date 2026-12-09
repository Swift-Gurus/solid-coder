"""Starts a rule workflow for a review unit identified only by name."""

from harness.flow.flow_start_result import FlowStartResult
from harness.run.flow_run_orchestrating import FlowRunOrchestrating

from testSupport.harness.workflow.parameters.review_unit_workflow_context import (
    ReviewUnitWorkflowContext,
)
from testSupport.harness.workflow.parameters.review_unit_workflow_parameters import (
    ReviewUnitWorkflowParameters,
)
from testSupport.harness.workflow.parameters.review_unit_workflow_target import (
    ReviewUnitWorkflowTarget,
)
from testSupport.workflows.review.validation.rule_review_unit_fixture import (
    RuleReviewUnitFixture,
)
from testSupport.workflows.review.validation.rule_workflow_starting import (
    RuleWorkflowStarting,
)

"""
solid-name: RuleWorkflowStarter
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Starts a bundled rule workflow run for a review unit that is identified only by its name.
"""


class RuleWorkflowStarter(RuleWorkflowStarting):
    def __init__(
        self,
        orchestrator: FlowRunOrchestrating,
        workflow_id: str,
        unit: RuleReviewUnitFixture,
    ) -> None:
        self._orchestrator = orchestrator
        self._workflow_id = workflow_id
        self._unit = unit

    def fixture(self) -> RuleReviewUnitFixture:
        return self._unit

    def start(self) -> FlowStartResult:
        parameters = ReviewUnitWorkflowParameters(
            review_unit=ReviewUnitWorkflowContext(
                target=ReviewUnitWorkflowTarget(name=self._unit.name)
            )
        )
        return self._orchestrator.flow_start(self._workflow_id, parameters.model_dump())

    def start_for(self, source: str) -> FlowStartResult:
        return RuleWorkflowStarter(
            self._orchestrator,
            self._workflow_id,
            RuleReviewUnitFixture(self._unit.name, source),
        ).start()
