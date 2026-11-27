"""Contract for the default client protocol case."""

from typing import Protocol

from testSupport.harness.live_selection.case_definition import LiveCaseDefinition

"""
solid-name: DefaultLiveCaseCreating
solid-category: abstraction
solid-description: Contract for constructing default client protocol invocations.
"""


class DefaultLiveCaseCreating(Protocol):
    def create(self, backend: str) -> LiveCaseDefinition | None: ...
