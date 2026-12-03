"""Prefixes initial work without splitting equivalent authored instructions."""

from typing import Protocol

from harness.step.authored_instruction_matching import AuthoredInstructionMatching
from harness.step.authored_step_coordinate import AuthoredStepCoordinate
from harness.step.step_result import StepResult

"""
solid-name: PromptRecordReplacing
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for copying prompt records with updated presentation text.
"""


class PromptRecordReplacing(Protocol):
    def __call__[Record: (StepResult, AuthoredStepCoordinate)](
        self,
        record: Record,
        /,
        **changes: str | AuthoredStepCoordinate | None,
    ) -> Record: ...


"""
solid-name: InitialStepPromptPrefixing
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for prefixing initial ready-step and authored instructions.
"""


class InitialStepPromptPrefixing(Protocol):
    def prefix(self, steps: list[StepResult], context: str) -> list[StepResult]: ...


"""
solid-name: InitialStepPromptPrefixer
solid-category: service
solid-spec: [SPEC-080]
solid-description: Prefixes ready prompts and the first equivalent authored instruction group.
"""


class InitialStepPromptPrefixer(InitialStepPromptPrefixing):
    def __init__(
        self, instructions: AuthoredInstructionMatching, copy: PromptRecordReplacing
    ) -> None:
        self._instructions = instructions
        self._copy = copy

    def prefix(self, steps: list[StepResult], context: str) -> list[StepResult]:
        first = steps[0].authored_step if steps else None
        prepared = []
        for step in steps:
            authored = step.authored_step
            if (
                first is not None
                and authored is not None
                and self._instructions.find((first,), authored) is not None
            ):
                if authored.shared_prompt is None:
                    authored = self._copy(
                        authored, prompt=f"{context}\n\n{authored.prompt}"
                    )
                else:
                    authored = self._copy(
                        authored, shared_prompt=f"{context}\n\n{authored.shared_prompt}"
                    )
            prepared.append(
                self._copy(
                    step, prompt=f"{context}\n\n{step.prompt}", authored_step=authored
                )
            )
        return prepared
