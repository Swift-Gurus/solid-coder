"""Contract for verifying a preserved live workflow."""

from typing import Protocol

from testSupport.harness.workflow.preserved_live_workflow_run import (
    PreservedLiveWorkflowRun,
)

"""
solid-name: LiveWorkflowVerifying
solid-category: abstraction
solid-spec: [SPEC-039]
solid-description: Contract for verifying a preserved live workflow.
"""


class LiveWorkflowVerifying(Protocol):
    def verify_workflow(self, run: PreservedLiveWorkflowRun) -> None: ...
