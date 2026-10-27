"""
solid-name: FlowRunOrchestrating
solid-category: abstraction
solid-spec: [SPEC-031]
solid-description: Contract for unified access to all flow run operations.
"""

from __future__ import annotations

from harness.flow.flow_starting import FlowStarting
from harness.flow.flow_status_reading import FlowStatusReading
from harness.flow.flow_stepping import FlowStepping
from harness.run.active_run_lock_clearing import ActiveRunLockClearing


class FlowRunOrchestrating(
    FlowStarting, FlowStepping, FlowStatusReading, ActiveRunLockClearing
):
    """Composed protocol providing all flow MCP operations."""
