"""
solid-name: LauncherSutBuilder
solid-category: unit-test
solid-description: Builds the launcher scenario under a temporary directory with a python3.12 PATH entry.
"""

import subprocess
import sys
from pathlib import Path

from .fake_plugin_root import FakePluginRoot
from .launcher_environment_builder import LauncherEnvironmentBuilder
from .launcher_process import LauncherProcess
from .launcher_sut import LauncherSut
from .path_directory import PathDirectory


class LauncherSutBuilder:
    """Creates a plugin root, runtime home and default environment for the launcher."""

    LAUNCHER = (
        Path(__file__).resolve().parents[3] / "mcp-server" / "runtime" / "run-python.sh"
    )

    def __init__(self, base: Path) -> None:
        self._base = base

    def python_directory(self) -> PathDirectory:
        return PathDirectory(self._base / "bin-python").link(
            "python3.12", sys._base_executable
        )

    def foreign_virtualenv_directory(self) -> PathDirectory:
        """PATH entry whose python3.12 is another virtualenv lacking pip."""
        foreign = self._base / "foreign-venv"
        subprocess.run(
            [sys._base_executable, "-I", "-m", "venv", "--without-pip", str(foreign)],
            check=True,
        )
        return PathDirectory(self._base / "bin-foreign").link(
            "python3.12", str(foreign / "bin" / "python3.12")
        )

    def build(self) -> LauncherSut:
        plugin = FakePluginRoot(self._base / "plugin", self.LAUNCHER)
        plugin.install_launcher()
        plugin.write_requirements("# no runtime dependencies for the test plugin\n")
        runtime_home = self._base / "runtime-home"
        workdir = self._base / "unrelated-cwd"
        workdir.mkdir()
        home = self._base / "home"
        home.mkdir()
        environments = LauncherEnvironmentBuilder(runtime_home, home).with_path(
            self.python_directory().path
        )
        return LauncherSut(
            plugin,
            LauncherProcess(plugin.launcher),
            environments,
            runtime_home,
            workdir,
        )
