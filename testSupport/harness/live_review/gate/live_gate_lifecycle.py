"""Composes focused live review lifecycle roles."""

from typing import Protocol

from testSupport.harness.live_review.gate.live_gate_context_reading import (
    LiveGateContextReading,
)
from testSupport.harness.live_review.gate.live_gate_preparing import LiveGatePreparing
from testSupport.harness.live_review.gate.live_gate_running import LiveGateRunning
from testSupport.harness.live_review.gate.live_workflow_verifying import (
    LiveWorkflowVerifying,
)

"""
solid-name: LiveGateLifecycle
solid-category: abstraction
solid-spec: [SPEC-039]
solid-description: Contract for a complete live review test lifecycle.
"""


class LiveGateLifecycle(
    LiveGatePreparing,
    LiveGateRunning,
    LiveGateContextReading,
    LiveWorkflowVerifying,
    Protocol,
):
    pass
