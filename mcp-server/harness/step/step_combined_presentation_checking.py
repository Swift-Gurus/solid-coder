from typing import Protocol

from harness.step.step_def import StepDef

"""
solid-name: StepCombinedPresentationChecking
solid-category: abstraction
solid-spec: [SPEC-079]
solid-description: Contract for checking a step's effective combined presentation.
"""


class StepCombinedPresentationChecking(Protocol):
    def is_combined(self, step: StepDef) -> bool: ...
