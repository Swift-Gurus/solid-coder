"""Stages an isolated catalog project and cleans its runtime state."""

import shutil
import tempfile
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from hooks.support.hook_utils import solid_coder_project_dir

"""
solid-name: CatalogProjectPreparation
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Stages isolated workflow catalog projects for protocol checks.
"""


class CatalogProjectPreparation:
    def __init__(self, fixtures: Path) -> None:
        self._fixtures = fixtures

    @contextmanager
    def prepare(self) -> Iterator[Path]:
        with tempfile.TemporaryDirectory(
            prefix="solid-coder-catalog-e2e-"
        ) as temporary:
            root = Path(temporary)
            try:
                shutil.copytree(
                    self._fixtures / "workflows", root / ".solid-coder/workflows"
                )
                shutil.copyfile(
                    self._fixtures / "config.toml", root / ".solid-coder/config.toml"
                )
                yield root
            finally:
                shutil.rmtree(solid_coder_project_dir(root), ignore_errors=True)
