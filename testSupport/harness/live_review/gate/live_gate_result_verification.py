from pathlib import Path

from testSupport.harness.live_review.gate.live_gate_findings_verifying import (
    LiveGateFindingsVerifying,
    LiveGateLegacyFindingsVerifying,
    LiveGateWorkflowFindingsVerifying,
)

"""
solid-name: LiveGateResultVerification
solid-category: unit-test
solid-spec: [SPEC-039]
solid-description: Delegates persisted findings verification to the workflow or legacy capability.
"""


class LiveGateResultVerification(LiveGateFindingsVerifying):
    def __init__(
        self,
        workflow: LiveGateWorkflowFindingsVerifying,
        legacy: LiveGateLegacyFindingsVerifying,
    ) -> None:
        self._workflow = workflow
        self._legacy = legacy

    def verify(self, run_directory: Path, denial: str) -> None:
        self._workflow.verify(run_directory, denial)

    def verify_legacy(self) -> None:
        self._legacy.verify_legacy()
