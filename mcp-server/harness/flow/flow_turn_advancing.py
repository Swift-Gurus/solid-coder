from typing import Protocol

from harness.delegation.subagent.subagent_launch_failure import SubagentLaunchFailure
from harness.flow.flow_next_result import FlowNextResult
from harness.run.active_run_location import ActiveRunLocation

"""
solid-name: FlowTurnAdvancing
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for advancing one owned workflow turn from submitted outputs.
"""


class FlowTurnAdvancing(Protocol):
    def advance(
        self,
        location: ActiveRunLocation,
        outputs: dict | None,
        delegation_failures: list[SubagentLaunchFailure] | None,
    ) -> FlowNextResult: ...
