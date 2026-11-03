"""Formats the existing backend-neutral flow invocation instruction."""

from testSupport.harness.session.context.flow_instruction_formatting import (
    FlowInstructionFormatting,
)

"""
solid-name: FlowInstructionFormatter
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Formats live flow invocation instructions using the selected lifecycle tool names.
"""


class FlowInstructionFormatter(FlowInstructionFormatting):
    def instructions(
        self, workflow_id: str, parameters_json: str, start_tool: str, next_tool: str
    ) -> str:
        return (
            f"Call {start_tool} with flow={workflow_id!r} and params "
            f"equal to this JSON: {parameters_json}. "
            "Follow the instructions and submission schema returned by MCP "
            f"using {next_tool} until the flow reaches done, failed, "
            "or timed out. Do not edit files."
        )
