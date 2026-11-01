from collections.abc import Callable

from testSupport.harness.live_review.assertions.asserting import LiveReviewAsserting
from testSupport.harness.live_review.gate.live_gate_protocol_verifying import (
    LiveGateProtocolVerifying,
)
from testSupport.harness.workflow.preserved_live_workflow_run import (
    PreservedLiveWorkflowRun,
)

"""
solid-name: LiveWorkflowResultVerification
solid-category: unit-test
solid-spec: [SPEC-039]
solid-description: Verifies preserved live workflow findings and classifications.
"""


class LiveWorkflowResultVerification:
    def __init__(
        self,
        case,
        routing: LiveGateProtocolVerifying,
        assertions: LiveReviewAsserting,
        verify_protocol: Callable[[PreservedLiveWorkflowRun], None],
    ) -> None:
        self._case = case
        self._routing = routing
        self._assertions = assertions
        self._verify_protocol = verify_protocol

    def verify_workflow(self, run) -> None:
        case = self._case
        case.artifacts = run.session.artifact_directory
        self._routing.verify()
        self._verify_protocol(run)
        for expected in case._expectations:
            self._assertions.verify(run.run_directory, expected, case.content)
