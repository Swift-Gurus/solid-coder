"""
solid-name: FlowStepping
solid-category: abstraction
solid-spec: [SPEC-031]
solid-description: Contract for submitting step outputs and receiving the next ready steps or terminal status.
"""

from __future__ import annotations

from typing import Protocol

from harness.delegation.subagent.subagent_launch_failure import SubagentLaunchFailure
from harness.flow.flow_next_result import FlowNextResult


class FlowStepping(Protocol):
    def flow_next(
        self,
        outputs: dict | None = None,
        run_id: str | None = None,
        delegation_failures: list[SubagentLaunchFailure] | None = None,
    ) -> FlowNextResult: ...
