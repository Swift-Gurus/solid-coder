"""Places the prepared prospective source in an isolated rule's initial work."""

from collections.abc import Mapping
from typing import Protocol

from harness.flow.flow_def import FlowDef
from harness.flow.flow_validation_error import FlowValidationError
from harness.serialization.structured_model_decoding import StructuredModelDecoding
from harness.step.initial_step_prompt_prefixer import InitialStepPromptPrefixing
from harness.step.step_result import StepResult
from source.source_search_target import SourceSearchTarget

"""
solid-name: LinkedReviewPromptAugmenting
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for providing immutable prepared review source to an isolated rule's initial instructions.
"""


class LinkedReviewPromptAugmenting(Protocol):
    def augment(
        self, flow: FlowDef, params: dict, steps: list[StepResult]
    ) -> list[StepResult]: ...


"""
solid-name: LinkedReviewPromptAugmenter
solid-category: service
solid-spec: [SPEC-080]
solid-description: Enriches an isolated rule's initial instructions with its assigned prospective review source.
"""


class LinkedReviewPromptAugmenter(LinkedReviewPromptAugmenting):
    def __init__(
        self,
        decoder: StructuredModelDecoding[SourceSearchTarget],
        prompts: InitialStepPromptPrefixing,
    ) -> None:
        self._decoder = decoder
        self._prompts = prompts

    def augment(
        self, flow: FlowDef, params: dict, steps: list[StepResult]
    ) -> list[StepResult]:
        unit = params.get("review_unit")
        if flow.rule is None or not steps or not isinstance(unit, Mapping):
            return steps
        try:
            source = self._decoder.decode(unit.get("target"), "prepared review target")
        except FlowValidationError:
            return steps
        context = f"Prepared source for {source.name}\n\n{source.code}"
        return self._prompts.prefix(steps, context)
