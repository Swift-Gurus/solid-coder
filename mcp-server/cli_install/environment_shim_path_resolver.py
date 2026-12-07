"""Resolves the shim location from the environment."""

from collections.abc import Mapping
from pathlib import Path

from shim_path_resolving import ShimPathResolving

"""
solid-name: EnvironmentShimPathResolver
solid-category: service
solid-description: Resolves the shim path under SOLID_CODER_BIN_DIR when set, otherwise under ~/.local/bin.
"""


class EnvironmentShimPathResolver(ShimPathResolving):
    def __init__(
        self, environment: Mapping[str, str], home: Path, command_name: str
    ) -> None:
        self._environment = environment
        self._home = home
        self._command_name = command_name

    def resolve(self) -> Path:
        configured = self._environment.get("SOLID_CODER_BIN_DIR")
        directory = Path(configured) if configured else self._home / ".local" / "bin"
        return directory / self._command_name
