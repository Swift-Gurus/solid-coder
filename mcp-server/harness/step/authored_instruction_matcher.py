"""Matches complete bound instructions across presentation formats."""

from collections.abc import Sequence

from harness.step.authored_instruction_matching import AuthoredInstructionMatching
from harness.step.authored_step_reading import AuthoredStepReading
from harness.template.template_value_rendering import TemplateValueRendering

"""
solid-name: AuthoredInstructionMatcher
solid-category: service
solid-spec: [SPEC-045, SPEC-052, SPEC-068]
solid-description: Finds equivalent bound instructions without discarding differing prompts or output contracts.
"""


class AuthoredInstructionMatcher(AuthoredInstructionMatching):
    def __init__(
        self, prompt_text: TemplateValueRendering[AuthoredStepReading] | None = None
    ) -> None:
        self._prompt_text = prompt_text

    def find(
        self,
        instructions: Sequence[AuthoredStepReading],
        candidate: AuthoredStepReading,
    ) -> int | None:
        return next(
            (
                index
                for index, instruction in enumerate(instructions)
                if instruction.workflow_id == candidate.workflow_id
                and instruction.step_id == candidate.step_id
                and self._text(instruction) == self._text(candidate)
                and instruction.outputs == candidate.outputs
            ),
            None,
        )

    def _text(self, step: AuthoredStepReading) -> str:
        return (
            self._prompt_text.render(step)
            if self._prompt_text is not None
            else step.prompt
        )
