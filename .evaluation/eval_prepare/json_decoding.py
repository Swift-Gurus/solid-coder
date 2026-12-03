"""Decodes one line of text into a JSON object."""

from typing import Protocol

"""
solid-name: JsonDecoding
solid-category: abstraction
solid-description: Contract that defines how a line of text becomes a structured object when it is valid.
"""


class JsonDecoding(Protocol):
    def decode(self, line: str) -> dict | None: ...
