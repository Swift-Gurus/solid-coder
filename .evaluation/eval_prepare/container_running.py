"""Builds, runs and removes container images; the single Docker boundary."""

from collections.abc import Sequence
from pathlib import Path
from typing import Protocol

"""
solid-name: ContainerRunning
solid-category: abstraction
solid-description: Contract for building a container image, running a command in it with input, and removing it.
"""


class ContainerRunning(Protocol):
    def build_image(self, context: Path) -> str: ...

    def run_with_input(
        self,
        image: str,
        command: Sequence[str],
        working_directory: str,
        standard_input: str,
    ) -> str: ...

    def remove_image(self, image: str) -> None: ...
