"""Groups the helpers of one aggregate Code Smells run under test."""

from dataclasses import dataclass
from pathlib import Path

from harness.flow.flow_next_result import FlowNextResult
from harness.support.operation_workflow_integration_driver import (
    OperationWorkflowIntegrationDriver,
)

from testSupport.workflows.review.rules.code_smells.aggregate_batch_submitter import (
    AggregateBatchSubmitter,
)
from testSupport.workflows.review.rules.code_smells.aggregate_declaration_responses import (
    AggregateDeclarationResponses,
)
from testSupport.workflows.review.rules.code_smells.aggregate_result_assertions import (
    AggregateResultAssertions,
)

"""
solid-name: CodeSmellsAggregateSession
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Provides the started aggregate review of two files together with the helpers needed to submit replies and assert outcomes.
"""


@dataclass(frozen=True)
class CodeSmellsAggregateSession:
    root: Path
    driver: OperationWorkflowIntegrationDriver
    code: str
    started: FlowNextResult
    submitter: AggregateBatchSubmitter
    responses: AggregateDeclarationResponses
    assertions: AggregateResultAssertions
