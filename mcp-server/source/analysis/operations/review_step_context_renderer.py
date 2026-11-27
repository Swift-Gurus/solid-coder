from harness.flow.flow_validation_error import FlowValidationError
from harness.serialization.structured_model_decoding import StructuredModelDecoding
from harness.step.step_presentation_value import StepPresentationValue
from harness.template.template_value_rendering import TemplateValueRendering
from source.analysis.matching.source_member_contribution import SourceMemberContribution
from source.analysis.operations.labeled_source_member import LabeledSourceMember
from source.analysis.operations.source_declaration_context import (
    SourceDeclarationContext,
)

"""
solid-name: ReviewStepContextRenderer
solid-category: service
solid-spec: [SPEC-079]
solid-description: Presents selected source member facts while retaining complete context when a focused view is unavailable.
"""


class ReviewStepContextRenderer(TemplateValueRendering[StepPresentationValue]):
    def __init__(
        self,
        items: StructuredModelDecoding[LabeledSourceMember],
        contexts: StructuredModelDecoding[SourceDeclarationContext],
        members: TemplateValueRendering[SourceMemberContribution],
    ) -> None:
        self._items = items
        self._contexts = contexts
        self._members = members

    def render(self, value: StepPresentationValue) -> str:
        try:
            item = self._items.decode(value.context.item.value, "source member task")
        except FlowValidationError:
            return value.fallback
        for step in value.context.completed_steps.entries:
            try:
                context = self._contexts.decode(
                    step.value.to_dict(), "source declaration context"
                )
            except FlowValidationError:
                continue
            if context.header and any(
                member.reference == item.reference for member in context.members
            ):
                return context.header + "\n\n" + self._members.render(item)
        return value.fallback
