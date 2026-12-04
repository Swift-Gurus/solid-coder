"""Verifies the plugin launcher runs scripts on its own managed virtualenv."""

import shutil
from importlib import import_module
from pathlib import Path

import pytest

LauncherSutBuilder = import_module(
    "testSupport.mcp-server.runtime.launcher_sut_builder"
).LauncherSutBuilder
PathDirectory = import_module(
    "testSupport.mcp-server.runtime.path_directory"
).PathDirectory

PREFIX_PROBE = "import sys\nprint(sys.prefix)\n"
ECHO_PROBE = (
    "import os, sys\n"
    "print(os.path.basename(os.getcwd()))\n"
    "print(','.join(sys.argv[1:]))\n"
    "print(sys.stdin.read())\n"
    "sys.exit(7)\n"
)
PIP_PROBE = "import pip, sys\nprint(sys.prefix)\n"
JSON_PROBE = "import json\nprint(json.__file__)\n"


"""
solid-name: TestRunPythonLauncher
solid-category: unit-test
solid-description: Verifies the launcher provisions, reuses and isolates its runtime virtualenv.
"""


class TestRunPythonLauncher:
    @pytest.fixture(autouse=True)
    def prepare(self, tmp_path: Path) -> None:
        self.base = tmp_path
        self.builder = LauncherSutBuilder(tmp_path)
        self.sut = self.builder.build()

    def test_runs_script_on_managed_venv_even_when_path_python_is_a_decoy(
        self,
    ) -> None:
        self.sut.plugin.write_script("probe.py", PREFIX_PROBE)
        self.sut.run("probe.py")
        decoy = PathDirectory(self.base / "bin-decoy").write_executable(
            "python3.12", "#!/bin/sh\necho decoy\nexit 97\n"
        )
        env = self.sut.environments.with_path(
            decoy.path, self.builder.python_directory().path
        ).build()

        result = self.sut.run("probe.py", env=env)

        assert result.returncode == 0, result.stderr
        assert result.stdout.strip().startswith(str(self.sut.runtime_home / "venvs"))

    def test_resolves_relative_script_and_passes_arguments_stdin_and_exit_code(
        self,
    ) -> None:
        self.sut.plugin.write_script("scripts/echo.py", ECHO_PROBE)

        result = self.sut.run("scripts/echo.py", "a", "b", stdin="hello")

        assert result.stdout.splitlines() == ["unrelated-cwd", "a,b", "hello"]
        assert result.returncode == 7

    def test_uses_absolute_script_path_as_is(self) -> None:
        script = self.sut.plugin.write_script("elsewhere/probe.py", PREFIX_PROBE)

        result = self.sut.run(str(script))

        assert result.returncode == 0, result.stderr

    def test_first_run_stdout_contains_only_script_output(self) -> None:
        self.sut.plugin.write_script("probe.py", "print('only-this')\n")

        result = self.sut.run("probe.py")

        assert result.stdout == "only-this\n"

    def test_second_run_reuses_the_venv(self) -> None:
        self.sut.plugin.write_script("probe.py", PREFIX_PROBE)
        self.sut.run("probe.py")
        [venv] = self.sut.venv_dirs()
        marker = venv / ".solid-coder-ready"
        first_marker_mtime = marker.stat().st_mtime_ns
        first_inode = venv.stat().st_ino

        result = self.sut.run("probe.py")

        assert result.returncode == 0, result.stderr
        assert marker.stat().st_mtime_ns == first_marker_mtime
        assert venv.stat().st_ino == first_inode
        assert self.sut.venv_dirs() == [venv]

    def test_changed_requirements_use_a_different_venv(self) -> None:
        self.sut.plugin.write_script("probe.py", PREFIX_PROBE)
        self.sut.run("probe.py")
        self.sut.plugin.write_requirements("# a different requirement set\n")

        self.sut.run("probe.py")

        assert len(self.sut.venv_dirs()) == 2

    def test_concurrent_first_launches_all_succeed_with_one_venv(self) -> None:
        self.sut.plugin.write_script("probe.py", PREFIX_PROBE)

        results = self.sut.run_concurrently(4, "probe.py")

        assert [r.returncode for r in results] == [0, 0, 0, 0], [
            r.stderr for r in results
        ]
        assert len(self.sut.venv_dirs()) == 1

    def test_recovers_a_stale_lock_left_by_a_dead_process(self) -> None:
        self.sut.plugin.write_script("probe.py", PREFIX_PROBE)
        self.sut.run("probe.py")
        [venv] = self.sut.venv_dirs()
        shutil.rmtree(venv)
        lock = venv.parent / f"{venv.name}.lock"
        lock.mkdir()
        (lock / "pid").write_text("999999\n")

        result = self.sut.run("probe.py")

        assert result.returncode == 0, result.stderr
        assert not lock.exists()

    def test_fails_with_message_when_neither_uv_nor_python_is_on_path(self) -> None:
        self.sut.plugin.write_script("probe.py", PREFIX_PROBE)
        env = self.sut.environments.with_path().build()

        result = self.sut.run("probe.py", env=env)

        assert result.returncode == 1
        assert "solid-coder: needs uv or python3.12 on PATH" in result.stderr
        assert result.stdout == ""

    def test_fails_with_usage_when_script_argument_is_missing(self) -> None:
        result = self.sut.run()

        assert result.returncode == 64
        assert "usage" in result.stderr.lower()

    def test_provisions_with_pip_when_uv_is_not_on_path(self) -> None:
        self.sut.plugin.write_script("probe.py", PREFIX_PROBE)

        result = self.sut.run("probe.py")

        assert result.returncode == 0, result.stderr
        assert result.stdout.strip().startswith(str(self.sut.runtime_home / "venvs"))

    def test_provisions_with_uv_when_uv_is_on_path(self) -> None:
        uv = shutil.which("uv")
        if uv is None:
            pytest.skip("uv is not installed")
        uv_directory = PathDirectory(self.base / "bin-uv").link("uv", uv)
        env = self.sut.environments.with_path(
            uv_directory.path, self.builder.python_directory().path
        ).build()
        self.sut.plugin.write_script("probe.py", PREFIX_PROBE)

        result = self.sut.run("probe.py", env=env)

        assert result.returncode == 0, result.stderr
        assert result.stdout.strip().startswith(str(self.sut.runtime_home / "venvs"))

    def test_first_launch_ignores_a_foreign_virtualenv_python_on_path(self) -> None:
        foreign = self.builder.foreign_virtualenv_directory()
        env = self.sut.environments.with_path(foreign.path).build()
        self.sut.plugin.write_script("probe.py", PIP_PROBE)

        result = self.sut.run("probe.py", env=env)

        assert result.returncode == 0, result.stderr
        assert result.stdout.strip().startswith(str(self.sut.runtime_home / "venvs"))

    def test_ignores_pythonpath_that_shadows_standard_modules(self) -> None:
        shadow = self.base / "shadow"
        shadow.mkdir()
        (shadow / "json.py").write_text("SHADOW = True\n")
        self.sut.plugin.write_script("probe.py", JSON_PROBE)
        env = self.sut.environments.with_variable("PYTHONPATH", str(shadow)).build()

        result = self.sut.run("probe.py", env=env)

        assert result.returncode == 0, result.stderr
        assert str(shadow) not in result.stdout
