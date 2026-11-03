"""Defines flow invocation instruction rendering."""

from typing import Protocol

"""
solid-name: FlowInstructionFormatting
solid-category: abstraction
solid-spec: [SPEC-077]
solid-description: Contract for formatting live workflow invocation instructions.
"""


class FlowInstructionFormatting(Protocol):
    def instructions(
        self, workflow_id: str, parameters_json: str, start_tool: str, next_tool: str
    ) -> str: ...
