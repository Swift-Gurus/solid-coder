"""Parses step outputs with optional nested field paths."""

from dataclasses import replace

from harness.step.step_output_reference import StepOutputReference
from harness.step.step_output_reference_parsing import StepOutputReferenceParsing
from harness.step.step_output_reference_syntax_error import (
    StepOutputReferenceSyntaxError,
)

"""
solid-name: StepOutputPathParser
solid-category: boundary
solid-description: Parses a step-output expression and preserves its nested field path using the authored output-reference grammar.
"""


class StepOutputPathParser(StepOutputReferenceParsing):
    def __init__(self, reference_parser: StepOutputReferenceParsing) -> None:
        self._reference_parser = reference_parser

    def parse(self, expression: str) -> StepOutputReference:
        components = expression.split(".")
        for boundary in range(len(components), 3, -1):
            try:
                reference = self._reference_parser.parse(
                    ".".join(components[:boundary])
                )
            except StepOutputReferenceSyntaxError:
                continue
            return replace(reference, path=tuple(components[boundary:]))
        raise StepOutputReferenceSyntaxError(expression)
