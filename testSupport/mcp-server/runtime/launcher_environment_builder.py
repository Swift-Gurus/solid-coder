"""
solid-name: LauncherEnvironmentBuilder
solid-category: unit-test
solid-description: Assembles the explicit process environment a launcher test runs with.
"""

from pathlib import Path


class LauncherEnvironmentBuilder:
    """Builds an environment with a controlled PATH and the runtime home."""

    SYSTEM_PATH = ("/usr/bin", "/bin")

    def __init__(self, runtime_home: Path, home: Path) -> None:
        self._runtime_home = runtime_home
        self._home = home
        self._path_entries: list[Path] = []
        self._variables: dict[str, str] = {}

    def with_path(self, *entries: Path) -> "LauncherEnvironmentBuilder":
        self._path_entries = list(entries)
        return self

    def with_variable(self, name: str, value: str) -> "LauncherEnvironmentBuilder":
        self._variables[name] = value
        return self

    def build(self) -> dict[str, str]:
        path = ":".join([*map(str, self._path_entries), *self.SYSTEM_PATH])
        return {
            "PATH": path,
            "HOME": str(self._home),
            "SOLID_CODER_RUNTIME_HOME": str(self._runtime_home),
            **self._variables,
        }
