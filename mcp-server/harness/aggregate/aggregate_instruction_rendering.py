"""Defines presentation of one addressed aggregate instruction."""

from typing import Protocol

from harness.aggregate.aggregate_instruction_group import AggregateInstructionGroup

"""
solid-name: AggregateInstructionRendering
solid-category: abstraction
solid-spec: [SPEC-045, SPEC-052, SPEC-068]
solid-description: Contract for rendering a bound aggregate instruction with its applicable submission coordinates.
"""


class AggregateInstructionRendering(Protocol):
    def render(self, group: AggregateInstructionGroup) -> str: ...
