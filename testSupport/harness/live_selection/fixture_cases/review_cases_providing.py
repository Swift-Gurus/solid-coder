"""Contract for fixture-derived review selections."""

from collections.abc import Iterable
from typing import Protocol

from testSupport.harness.live_selection.case_definition import LiveCaseDefinition

"""
solid-name: FixtureReviewCasesProviding
solid-category: abstraction
solid-description: Contract for discovering fixture-backed review invocations.
"""


class FixtureReviewCasesProviding(Protocol):
    def reviews(self, workflow: str | None = None) -> Iterable[LiveCaseDefinition]: ...
