from harness.step.authored_step_reading import AuthoredStepReading
from harness.template.template_value_rendering import TemplateValueRendering

"""
solid-name: SharedStepInstructionRenderer
solid-category: utility
solid-spec: [SPEC-079]
solid-description: Selects the shareable instruction text or complete prompt for one workflow task.
"""


class SharedStepInstructionRenderer(TemplateValueRendering[AuthoredStepReading]):
    def render(self, value: AuthoredStepReading) -> str:
        return value.prompt if value.shared_prompt is None else value.shared_prompt
