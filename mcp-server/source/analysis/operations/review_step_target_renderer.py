from harness.expression.nested_value_resolving import NestedValueResolving
from harness.interpolation.interpolation_error import InterpolationError
from harness.step.step_presentation_value import StepPresentationValue
from harness.template.template_value_rendering import TemplateValueRendering

"""
solid-name: ReviewStepTargetRenderer
solid-category: service
solid-spec: [SPEC-079]
solid-description: Presents the source target selected for a review task.
"""


class ReviewStepTargetRenderer(TemplateValueRendering[StepPresentationValue]):
    def __init__(self, values: NestedValueResolving) -> None:
        self._values = values

    def render(self, value: StepPresentationValue) -> str:
        unit = value.context.parameters.find("review_unit")
        if not unit.present:
            return value.fallback
        return (
            self._label(unit.value, ["batch_label"])
            or self._label(unit.value, ["target", "name"])
            or value.fallback
        )

    def _label(self, unit: object, path: list[str]) -> str | None:
        try:
            name = self._values.resolve(unit, path, "review target")
        except InterpolationError:
            return None
        return name if isinstance(name, str) and name else None
