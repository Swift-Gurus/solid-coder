"""Submits fake model replies for steps presented in batches."""

from harness.flow.flow_next_result import FlowNextResult
from harness.support.operation_workflow_integration_driver import (
    OperationWorkflowIntegrationDriver,
)

"""
solid-name: AggregateBatchSubmitter
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Submits a fake reply for one batched step, nesting it under the workflow alias when the batch is an aggregate presentation.
"""


class AggregateBatchSubmitter:
    def __init__(self, driver: OperationWorkflowIntegrationDriver) -> None:
        self._driver = driver

    def submit(self, step, output: dict) -> FlowNextResult:
        if step.batch.mode.value != "aggregate":
            return self._driver.advance({step.batch.label: output})
        return self._driver.advance(
            {
                step.batch.label: {
                    step.batch.workflow_alias: {
                        step.batch.authored_step.step_id: output,
                    }
                }
            }
        )
