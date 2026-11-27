from typing import Protocol

from harness.step.authored_step_reading import AuthoredStepReading

"""
solid-name: FlatInstructionSectionRendering
solid-category: abstraction
solid-spec: [SPEC-068]
solid-description: Contract for rendering a flat instruction section with its result schema.
"""


class FlatInstructionSectionRendering(Protocol):
    def render(self, instruction: AuthoredStepReading, number: int) -> str: ...
