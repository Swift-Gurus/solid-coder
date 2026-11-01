"""Coordinates injected live review collaborators."""

from testSupport.harness.live_review.gate.live_gate_context_reading import (
    LiveGateContextReading,
)
from testSupport.harness.live_review.gate.live_gate_preparing import LiveGatePreparing
from testSupport.harness.live_review.gate.live_gate_running import LiveGateRunning
from testSupport.harness.live_review.gate.live_workflow_verifying import (
    LiveWorkflowVerifying,
)

"""
solid-name: LiveGateCoordinator
solid-category: unit-test
solid-spec: [SPEC-039]
solid-description: Coordinates live review case execution.
"""


class LiveGateCoordinator:
    def __init__(
        self,
        preparation: LiveGatePreparing,
        execution: LiveGateRunning,
        verification: LiveWorkflowVerifying,
        context: LiveGateContextReading,
    ) -> None:
        self._preparation = preparation
        self._execution = execution
        self._verification = verification
        self._context = context

    def prepare(self) -> None:
        self._preparation.prepare()

    def run(self) -> None:
        self._execution.run()

    def project_root(self):
        return self._context.project_root()

    def scenario(self):
        return self._context.scenario()

    def verify_workflow(self, run) -> None:
        self._verification.verify_workflow(run)
