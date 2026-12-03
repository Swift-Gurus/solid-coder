"""Contract for write-gate invocation construction."""

from pathlib import Path
from typing import Protocol

from testSupport.harness.live_selection.case_definition import LiveCaseDefinition

"""
solid-name: LiveGateCaseCreating
solid-category: abstraction
solid-description: Contract for constructing fixture-backed write-gate invocations.
"""


class LiveGateCaseCreating(Protocol):
    def gate(
        self,
        mode: str,
        fixture: Path,
        expectation: Path,
        submission_format: str | None = None,
        *,
        parallel_delegate: str | None = None,
    ) -> LiveCaseDefinition: ...
