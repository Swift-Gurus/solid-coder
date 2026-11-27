from harness.flow.flow_validation_error import FlowValidationError
from harness.serialization.structured_model_decoding import StructuredModelDecoding
from harness.step.step_presentation_value import StepPresentationValue
from harness.template.template_value_rendering import TemplateValueRendering
from source.analysis.provenance.source_type_inspection_provenance import (
    SourceTypeInspectionProvenance,
)

"""
solid-name: InspectionStepContextRenderer
solid-category: service
solid-spec: [SPEC-079]
solid-description: Presents selected type inspection facts and delegates other task contexts.
"""


class InspectionStepContextRenderer(TemplateValueRendering[StepPresentationValue]):
    def __init__(
        self,
        items: StructuredModelDecoding[SourceTypeInspectionProvenance],
        inspections: TemplateValueRendering[list[SourceTypeInspectionProvenance]],
        delegate: TemplateValueRendering[StepPresentationValue],
    ) -> None:
        self._items = items
        self._inspections = inspections
        self._delegate = delegate

    def render(self, value: StepPresentationValue) -> str:
        try:
            item = self._items.decode(value.context.item.value, "inspection task")
        except FlowValidationError:
            return self._delegate.render(value)
        return self._inspections.render([item])
