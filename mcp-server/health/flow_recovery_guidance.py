"""Builds transport-independent recovery guidance for isolated review sessions."""

from flow_continuation_instruction_building import FlowContinuationInstructionBuilding

"""
solid-name: FlowRecoveryGuidance
solid-category: service
solid-spec: [SPEC-047, SPEC-052]
solid-description: Renders same-session recovery instructions for rejected workflow submissions.
"""


class FlowRecoveryGuidance(FlowContinuationInstructionBuilding):
    def build(self, run_id: str) -> str:
        return (
            "If flow_next returns a validation rejection, follow the returned recovery contract. "
            "Stay in the same model session, "
            f'keep the same run_id="{run_id}", and reuse the completed analysis. '
            "When accepted assignments are already saved, construct and submit only the "
            "pending or rejected subset described by the returned schema. "
            "When no assignments from a call were saved, resubmit the complete aggregate "
            "using the exact preceding schema and addresses. "
            "Do not call flow_start or hand recovery to the parent session. "
            "Continue with flow_next until the workflow reports completion or terminal failure. "
            "A validation rejection alone is recoverable."
        )
