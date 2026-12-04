"""
solid-name: FakePluginRoot
solid-category: unit-test
solid-description: Lays out a disposable plugin root holding a copy of the launcher, requirements and probe scripts.
"""

import shutil
from pathlib import Path


class FakePluginRoot:
    """Creates and fills a throwaway plugin directory for launcher tests."""

    def __init__(self, root: Path, launcher_source: Path) -> None:
        self._root = root
        self._launcher_source = launcher_source

    @property
    def root(self) -> Path:
        return self._root

    @property
    def launcher(self) -> Path:
        return self._root / "mcp-server" / "runtime" / "run-python.sh"

    @property
    def requirements(self) -> Path:
        return self._root / "requirements-runtime.txt"

    def install_launcher(self) -> None:
        self.launcher.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(self._launcher_source, self.launcher)

    def write_requirements(self, text: str) -> None:
        self.requirements.write_text(text)

    def write_script(self, relative_name: str, source: str) -> Path:
        script = self._root / relative_name
        script.parent.mkdir(parents=True, exist_ok=True)
        script.write_text(source)
        return script
