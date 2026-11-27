from harness.step.step_presentation_value import StepPresentationValue
from harness.template.template_value_rendering import TemplateValueRendering

"""
solid-name: ReviewStepPresentationRenderer
solid-category: service
solid-spec: [SPEC-079]
solid-description: Presents the target or source facts of a review task.
"""


class ReviewStepPresentationRenderer(TemplateValueRendering[StepPresentationValue]):
    def __init__(
        self,
        targets: TemplateValueRendering[StepPresentationValue],
        contexts: TemplateValueRendering[StepPresentationValue],
    ) -> None:
        self._targets = targets
        self._contexts = contexts

    def render(self, value: StepPresentationValue) -> str:
        renderer = self._targets if value.kind == "target" else self._contexts
        return renderer.render(value)
