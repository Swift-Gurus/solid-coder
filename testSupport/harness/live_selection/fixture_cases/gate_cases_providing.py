"""Contract for fixture-derived gate selections."""

from collections.abc import Iterable
from typing import Protocol

from testSupport.harness.live_selection.case_definition import LiveCaseDefinition

"""
solid-name: FixtureGateCasesProviding
solid-category: abstraction
solid-description: Contract for discovering fixture-backed gate invocations.
"""


class FixtureGateCasesProviding(Protocol):
    def gates(self, *, parallel: bool = False) -> Iterable[LiveCaseDefinition]: ...
