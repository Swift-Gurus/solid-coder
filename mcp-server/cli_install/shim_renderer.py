"""Renders the solid-coder-build shim script."""

from pathlib import Path

from shim_marker import ShimMarker
from shim_rendering import ShimRendering

"""
solid-name: ShimRenderer
solid-category: service
solid-description: Renders the POSIX shell shim that launches the apple-build command line from a plugin root.
"""


class ShimRenderer(ShimRendering):
    def __init__(self, marker: ShimMarker, command_name: str, script: str) -> None:
        self._marker = marker
        self._command_name = command_name
        self._script = script

    def render(self, plugin_root: Path) -> str:
        launcher = plugin_root / "mcp-server" / "runtime" / "run-python.sh"
        return (
            "#!/bin/sh\n"
            f"{self._marker.ownership_line(self._command_name)}\n"
            f"{self._marker.root_line(plugin_root)}\n"
            f'exec sh "{launcher}" {self._script} "$@"\n'
        )
