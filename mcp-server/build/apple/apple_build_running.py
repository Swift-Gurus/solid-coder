"""Defines running of apple builds and tests."""

from typing import Protocol

"""
solid-name: AppleBuildRunning
solid-category: abstraction
solid-description: Contract for building a target and running tests, returning a summary string.
"""


class AppleBuildRunning(Protocol):
    def build(
        self, target: str, project_path: str | None, configuration: str
    ) -> str: ...

    def test(
        self, target: str, project_path: str | None, skip_ui_tests: bool
    ) -> str: ...
