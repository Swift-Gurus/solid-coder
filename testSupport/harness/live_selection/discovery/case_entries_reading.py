"""Contract for discovering keyed live invocations."""

from collections.abc import Hashable
from typing import Protocol

from testSupport.harness.live_selection.case_definition import LiveCaseDefinition

"""
solid-name: LiveCaseEntriesReading
solid-category: abstraction
solid-description: Contract for discovering selected live case entries.
"""


class LiveCaseEntriesReading(Protocol):
    def read(
        self, category: str, backend: str, workflow: str | None = None
    ) -> dict[Hashable, LiveCaseDefinition]: ...
