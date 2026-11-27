"""Composes transport guidance with an injected workflow recovery policy."""

from flow_continuation_instruction_building import FlowContinuationInstructionBuilding

"""
solid-name: RecoveringFlowContinuationInstructionBuilder
solid-category: service
solid-spec: [SPEC-047, SPEC-052]
solid-description: Decorates flow continuation instructions with shared recovery guidance.
"""


class RecoveringFlowContinuationInstructionBuilder(FlowContinuationInstructionBuilding):
    def __init__(
        self,
        delegate: FlowContinuationInstructionBuilding,
        recovery: FlowContinuationInstructionBuilding,
    ) -> None:
        self._delegate = delegate
        self._recovery = recovery

    def build(self, run_id: str) -> str:
        return f"{self._delegate.build(run_id)}\n\n{self._recovery.build(run_id)}"
