"""Stages an isolated routing workflow with the requested classification input."""

import shutil
import tempfile
from collections.abc import Callable
from pathlib import Path

from flow_e2e.classification_case import ClassificationCase

"""
solid-name: FlowClassificationPreparation
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Stages isolated classification workflow packages with scenario-specific prompt content.
"""


class FlowClassificationPreparation:
    # Routing variants retain this package's workflow.yaml and prompts directory.
    # Source-review preparation provisions Swift candidates and rule expectations.
    def __init__(self, package: Path, write: Callable[[Path, str], None]) -> None:
        self._package = package
        self._write = write

    def prepare(
        self,
        case: ClassificationCase,
        verify: Callable[[Path, ClassificationCase], None],
    ) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            workflow_package = Path(temporary_directory) / "flows"
            shutil.copytree(self._package, workflow_package)
            self._write(workflow_package, case.text)
            verify(workflow_package / "workflow.yaml", case)
