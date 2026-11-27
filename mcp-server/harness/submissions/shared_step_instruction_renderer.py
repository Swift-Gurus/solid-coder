from harness.step.authored_step_reading import AuthoredStepReading
from harness.template.template_value_rendering import TemplateValueRendering

"""
solid-name: SharedStepInstructionRenderer
solid-category: utility
solid-spec: [SPEC-079]
solid-description: Renders the shared instruction text of one workflow task.
"""


class SharedStepInstructionRenderer(TemplateValueRendering[AuthoredStepReading]):
    def render(self, value: AuthoredStepReading) -> str:
        if value.shared_prompt is None:
            raise ValueError(
                "Shared instruction rendering requires resolved presentation context"
            )
        return f"Step: {value.step_id}\n{value.shared_prompt}"
