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
            "For invalid MCP arguments, correct the call using the current submission schema. "
            "Stay in the same model session, "
            f'keep the same run_id="{run_id}", and reuse the completed analysis. '
            "When accepted assignments are already saved, construct and submit only the "
            "pending or rejected subset described by the returned schema. "
            "When no assignments from a call were saved, resubmit the complete aggregate "
            "using the exact preceding schema and addresses. "
            "Do not call flow_start or hand recovery to the parent session. "
            "Continue with flow_next until the workflow reports completion or terminal failure. "
            "A validation rejection alone is recoverable.\n\n"
            "If flow_next encounters an MCP server or transport failure, "
            f'report run_id="{run_id}" and end the review immediately. Include the error '
            "in your final response. An MCP error flag on a validation rejection still calls "
            "for the correction described above."
        )
