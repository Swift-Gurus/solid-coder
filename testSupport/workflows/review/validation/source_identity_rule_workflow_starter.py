"""Starts a rule workflow for source text addressed by an unwritten file identity."""

from pathlib import Path

from harness.flow.flow_start_result import FlowStartResult
from harness.run.flow_run_orchestrating import FlowRunOrchestrating

from testSupport.workflows.review.validation.rule_review_unit_fixture import (
    RuleReviewUnitFixture,
)
from testSupport.workflows.review.validation.rule_workflow_starting import (
    RuleWorkflowStarting,
)

"""
solid-name: SourceIdentityRuleWorkflowStarter
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Starts a rule workflow for source text supplied inline together with the path identity of a file that does not exist on disk.
"""


class SourceIdentityRuleWorkflowStarter(RuleWorkflowStarting):
    def __init__(
        self,
        orchestrator: FlowRunOrchestrating,
        workflow_id: str,
        unit: RuleReviewUnitFixture,
        source_identity: Path,
    ) -> None:
        self._orchestrator = orchestrator
        self._workflow_id = workflow_id
        self._unit = unit
        self._source_identity = source_identity

    def fixture(self) -> RuleReviewUnitFixture:
        return self._unit

    def start(self) -> FlowStartResult:
        return self.start_for(self._unit.source)

    def start_for(self, source: str) -> FlowStartResult:
        return self._orchestrator.flow_start(
            self._workflow_id,
            {
                "review_unit": {
                    "target": {
                        "name": self._unit.name,
                        "source_identity": str(self._source_identity),
                        "code": source,
                    }
                }
            },
        )
