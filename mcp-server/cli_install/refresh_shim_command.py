"""Refreshes a stale solid-coder-build shim."""

from pathlib import Path

from shim_commanding import ShimCommanding
from shim_inspecting import ShimInspecting
from shim_outcome import ShimOutcome
from shim_path_resolving import ShimPathResolving
from shim_reading import ShimReading
from shim_rendering import ShimRendering
from shim_writing import ShimWriting

"""
solid-name: RefreshShimCommand
solid-category: service
solid-description: Rewrites an existing generated shim when it records a different plugin root, and never creates one.
"""


class RefreshShimCommand(ShimCommanding):
    def __init__(
        self,
        plugin_root: Path,
        location: ShimPathResolving,
        renderer: ShimRendering,
        inspector: ShimInspecting,
        reader: ShimReading,
        writer: ShimWriting,
    ) -> None:
        self._plugin_root = plugin_root
        self._location = location
        self._renderer = renderer
        self._inspector = inspector
        self._reader = reader
        self._writer = writer

    def run(self) -> ShimOutcome:
        shim = self._location.resolve()
        existing = self._reader.read(shim)
        if existing is None or not self._inspector.is_ours(existing):
            return ShimOutcome(0)
        if self._inspector.recorded_root(existing) == str(self._plugin_root):
            return ShimOutcome(0)
        self._writer.write(shim, self._renderer.render(self._plugin_root))
        return ShimOutcome(0)
