"""Locates an explicitly addressed linked run through its project journal."""

from pathlib import Path
from typing import Protocol

from harness.delegation.delegation_reading import DelegationReading
from harness.delegation.delegation_run_paths import DelegationRunPaths
from harness.project_context import ProjectDirectoryReading

"""
solid-name: LinkedRunLookingUp
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for finding an explicitly addressed linked run within the current project.
"""


class LinkedRunLookingUp(Protocol):
    def locate(self, root: Path, run_id: str) -> Path | None: ...


"""
solid-name: LinkedRunLookup
solid-category: service
solid-spec: [SPEC-080]
solid-description: Resolves a registered child run to its validated immediate-owner log directory.
"""


class LinkedRunLookup(LinkedRunLookingUp):
    def __init__(
        self,
        reader: DelegationReading,
        paths: DelegationRunPaths,
        project: ProjectDirectoryReading,
    ) -> None:
        self._reader = reader
        self._paths = paths
        self._project = project

    def locate(self, root: Path, run_id: str) -> Path | None:
        record = self._reader.by_child(root, run_id)
        if record is None:
            return None
        path = self._paths.child(root, record, self._project.read())
        if not path.is_dir():
            raise FileNotFoundError(f"Linked run {run_id} has no run directory")
        return path
