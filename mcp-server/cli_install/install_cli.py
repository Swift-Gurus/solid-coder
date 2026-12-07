"""Installs or refreshes the solid-coder-build command shim."""

import os
import sys
from pathlib import Path

_PLUGIN_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(_PLUGIN_ROOT / "mcp-server"))

from atomic_shim_writer import AtomicShimWriter
from diagnostics.stderr_logger import StderrLogger
from environment_path_checker import EnvironmentPathChecker
from environment_shim_path_resolver import EnvironmentShimPathResolver
from file_shim_reader import FileShimReader
from install_cli_application import InstallCliApplication
from install_cli_command_parser import InstallCliCommandParser
from install_shim_command import InstallShimCommand
from process.system_process_exit import SystemProcessExit
from refresh_shim_command import RefreshShimCommand
from shim_inspector import ShimInspector
from shim_marker import ShimMarker
from shim_renderer import ShimRenderer
from silent_shim_command import SilentShimCommand
from stdio.outgoing.stdout_writer import StdoutWriter

COMMAND_NAME = "solid-coder-build"
TARGET_SCRIPT = "mcp-server/build/apple/apple_build_cli.py"
SHIM_MODE = 0o755


def build_application() -> InstallCliApplication:
    marker = ShimMarker()
    location = EnvironmentShimPathResolver(os.environ, Path.home(), COMMAND_NAME)
    renderer = ShimRenderer(marker, COMMAND_NAME, TARGET_SCRIPT)
    inspector = ShimInspector(marker)
    reader = FileShimReader()
    writer = AtomicShimWriter(SHIM_MODE)
    install = InstallShimCommand(
        _PLUGIN_ROOT,
        location,
        renderer,
        inspector,
        reader,
        writer,
        EnvironmentPathChecker(os.environ),
    )
    refresh = RefreshShimCommand(
        _PLUGIN_ROOT, location, renderer, inspector, reader, writer
    )
    return InstallCliApplication(
        parser=InstallCliCommandParser("install_cli", ["install", "refresh"]),
        commands={
            "install": install,
            "refresh": SilentShimCommand(refresh, StderrLogger()),
        },
        output=StdoutWriter(),
        process=SystemProcessExit(),
    )


def main() -> None:
    build_application().run(sys.argv[1:])


if __name__ == "__main__":
    main()
