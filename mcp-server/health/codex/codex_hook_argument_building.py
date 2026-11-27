"""Contract for child lifecycle hook configuration."""

from typing import Protocol

"""
solid-name: CodexHookArgumentBuilding
solid-category: abstraction
solid-description: Contract for constructing child lifecycle hook arguments.
"""


class CodexHookArgumentBuilding(Protocol):
    def build(self) -> list[str]: ...
