"""Detects build systems through the apple-build server module."""

from types import ModuleType

from apple_build_system_detecting import AppleBuildSystemDetecting

"""
solid-name: AppleBuildServerDetector
solid-category: boundary-adapter
solid-description: Discovers the build system of a project by delegating to the apple-build server.
"""


class AppleBuildServerDetector(AppleBuildSystemDetecting):
    def __init__(self, server: ModuleType) -> None:
        self._server = server

    def system(self, project_path: str | None) -> str:
        first_line = self.describe(project_path).splitlines()[0]
        return first_line.removeprefix("system:").strip()

    def describe(self, project_path: str | None) -> str:
        return self._server.detect_build_system(project_path)
