"""Contract for fixture-backed review invocation construction."""

from pathlib import Path
from typing import Protocol

from testSupport.harness.live_selection.case_definition import LiveCaseDefinition

"""
solid-name: LiveReviewCaseCreating
solid-category: abstraction
solid-description: Contract for constructing fixture-backed live review invocations.
"""


class LiveReviewCaseCreating(Protocol):
    def create(
        self, workflows: tuple[str, ...], fixture: Path, expectations: tuple[Path, ...]
    ) -> LiveCaseDefinition: ...
