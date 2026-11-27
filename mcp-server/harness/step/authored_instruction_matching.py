"""Defines lookup of equivalent bound workflow instructions."""

from collections.abc import Sequence
from typing import Protocol

from harness.step.authored_step_reading import AuthoredStepReading

"""
solid-name: AuthoredInstructionMatching
solid-category: abstraction
solid-spec: [SPEC-045, SPEC-052, SPEC-068]
solid-description: Contract for finding instructions with equivalent bound content and output contracts.
"""


class AuthoredInstructionMatching(Protocol):
    def find(
        self,
        instructions: Sequence[AuthoredStepReading],
        candidate: AuthoredStepReading,
    ) -> int | None: ...
