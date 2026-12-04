"""
solid-name: LauncherSut
solid-category: unit-test
solid-description: Exposes the prepared launcher scenario to tests as a small set of actions.
"""

import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .fake_plugin_root import FakePluginRoot
from .launcher_environment_builder import LauncherEnvironmentBuilder
from .launcher_process import LauncherProcess


class LauncherSut:
    """Runs scripts through the launcher under a chosen PATH."""

    def __init__(
        self,
        plugin: FakePluginRoot,
        process: LauncherProcess,
        environments: LauncherEnvironmentBuilder,
        runtime_home: Path,
        workdir: Path,
    ) -> None:
        self.plugin = plugin
        self.runtime_home = runtime_home
        self._process = process
        self._environments = environments
        self._workdir = workdir

    @property
    def workdir(self) -> Path:
        return self._workdir

    @property
    def environments(self) -> LauncherEnvironmentBuilder:
        return self._environments

    def venv_dirs(self) -> list[Path]:
        venvs = self.runtime_home / "venvs"
        if not venvs.exists():
            return []
        return sorted(p for p in venvs.iterdir() if p.is_dir() and p.suffix != ".lock")

    def run(
        self, *arguments: str, env: dict[str, str] | None = None, stdin: str = ""
    ) -> "subprocess.CompletedProcess[str]":
        return self._process.run(
            list(arguments), env or self._environments.build(), self._workdir, stdin
        )

    def run_concurrently(
        self, count: int, *arguments: str
    ) -> "list[subprocess.CompletedProcess[str]]":
        env = self._environments.build()
        with ThreadPoolExecutor(max_workers=count) as pool:
            futures = [pool.submit(self.run, *arguments, env=env) for _ in range(count)]
            return [future.result() for future in futures]
