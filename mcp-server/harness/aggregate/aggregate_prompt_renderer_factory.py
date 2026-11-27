"""Constructs aggregate instruction presentation collaborators."""

from harness.aggregate.aggregate_applicability_renderer import (
    AggregateApplicabilityRenderer,
)
from harness.aggregate.aggregate_instruction_group_factory import (
    AggregateInstructionGroupFactory,
)
from harness.aggregate.aggregate_instruction_grouper import AggregateInstructionGrouper
from harness.aggregate.aggregate_instruction_renderer import (
    AggregateInstructionRenderer,
)
from harness.aggregate.aggregate_prompt_renderer import AggregatePromptRenderer
from harness.aggregate.aggregate_prompt_rendering import AggregatePromptRendering
from harness.step.authored_instruction_matcher import AuthoredInstructionMatcher

"""
solid-name: AggregatePromptRendererFactory
solid-category: factory
solid-spec: [SPEC-045, SPEC-052, SPEC-068]
solid-description: Constructs aggregate prompt rendering from shared bound-instruction matching and presentation capabilities.
"""


class AggregatePromptRendererFactory:
    def make(self) -> AggregatePromptRendering:
        return AggregatePromptRenderer(
            grouping=AggregateInstructionGrouper(
                AuthoredInstructionMatcher(), AggregateInstructionGroupFactory()
            ),
            instructions=AggregateInstructionRenderer(),
            applicability=AggregateApplicabilityRenderer(),
        )
