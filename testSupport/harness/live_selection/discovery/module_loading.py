"""Contract for resolving live test modules."""

from types import ModuleType
from typing import Protocol

"""
solid-name: LiveModuleLoading
solid-category: abstraction
solid-description: Contract for loading live contract definitions.
"""


class LiveModuleLoading(Protocol):
    def load(self, reference: str) -> ModuleType: ...
