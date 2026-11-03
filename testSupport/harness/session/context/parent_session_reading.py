"""Defines launching-session identity lookup."""

from typing import Protocol

"""
solid-name: ParentSessionReading
solid-category: abstraction
solid-spec: [SPEC-077]
solid-description: Contract for retrieving the identity of a launching parent session.
"""


class ParentSessionReading(Protocol):
    def identity(self) -> str: ...
