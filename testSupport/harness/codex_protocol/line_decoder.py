"""Decodes valid typed transcript records in order."""

from collections.abc import Callable

from pydantic import ValidationError

"""
solid-name: CodexTranscriptLineDecoder
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Collects valid typed transcript records while tolerating unrelated record formats.
"""


class CodexTranscriptLineDecoder[T]:
    def __init__(self, decode: Callable[[str], T]) -> None:
        self._decode = decode

    def decode(self, lines: list[str]) -> list[T]:
        events: list[T] = []
        for line in lines:
            try:
                events.append(self._decode(line))
            except ValidationError:
                continue
        return events
