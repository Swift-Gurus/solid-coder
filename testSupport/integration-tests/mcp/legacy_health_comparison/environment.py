"""Scopes only the environment keys owned by the legacy comparison."""

from collections.abc import Iterator, MutableMapping
from contextlib import contextmanager
from pathlib import Path

"""
solid-name: LegacyComparisonEnvironment
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Scopes and restores the environment keys owned by one legacy comparison.
"""


class LegacyComparisonEnvironment:
    def __init__(self, environment: MutableMapping[str, str]) -> None:
        self._environment = environment

    @contextmanager
    def preserve(self) -> Iterator[None]:
        previous_home = self._environment.get("CODEX_HOME")
        previous_project = self._environment.get("CLAUDE_PROJECT_DIR")
        try:
            yield
        finally:
            for key, value in (
                ("CODEX_HOME", previous_home),
                ("CLAUDE_PROJECT_DIR", previous_project),
            ):
                if value is None:
                    self._environment.pop(key, None)
                else:
                    self._environment[key] = value

    def activate(self, home: Path, project_root: Path) -> None:
        self._environment["CODEX_HOME"] = str(home)
        self._environment["CLAUDE_PROJECT_DIR"] = str(project_root)
