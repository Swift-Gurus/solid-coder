"""Defines build-system discovery for apple-build commands."""

from typing import Protocol

"""
solid-name: AppleBuildSystemDetecting
solid-category: abstraction
solid-description: Contract for discovering which build system a project path uses.
"""


class AppleBuildSystemDetecting(Protocol):
    def system(self, project_path: str | None) -> str: ...

    def describe(self, project_path: str | None) -> str: ...
