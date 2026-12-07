"""Runs builds and tests through the apple-build server module."""

from types import ModuleType

from apple_build_running import AppleBuildRunning

"""
solid-name: AppleBuildServerRunner
solid-category: boundary-adapter
solid-description: Builds targets and runs tests by delegating to the apple-build server tools.
"""


class AppleBuildServerRunner(AppleBuildRunning):
    def __init__(self, server: ModuleType) -> None:
        self._server = server

    def build(self, target: str, project_path: str | None, configuration: str) -> str:
        return self._server.build(target, project_path, configuration)

    def test(self, target: str, project_path: str | None, skip_ui_tests: bool) -> str:
        return self._server.test(
            target, project_path=project_path, skip_ui_tests=skip_ui_tests
        )
