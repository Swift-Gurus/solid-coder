from testSupport.harness.live_review.gate.live_gate_fixture_contracts import (
    LiveGateHookProcessRunning,
)
from testSupport.harness.live_review.gate.live_gate_request_execution import (
    LiveGateRequestExecution,
)
from testSupport.harness.live_review.gate.live_gate_result_verifying import (
    LiveGateResultVerifying,
)
from testSupport.harness.live_review.gate.live_gate_running import LiveGateRunning

"""
solid-name: LiveGateExecutionFactory
solid-category: unit-test
solid-spec: [SPEC-039]
solid-description: Creates live review gate executions for fixture cases.
"""


class LiveGateExecutionFactory:
    def __init__(self, process: LiveGateHookProcessRunning) -> None:
        self._process = process

    def make(
        self,
        case,
        verification: LiveGateResultVerifying,
    ) -> LiveGateRunning:
        return LiveGateRequestExecution(case, verification, self._process)
