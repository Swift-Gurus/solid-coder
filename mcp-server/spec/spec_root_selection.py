"""Connects spec root selection to the current Claude process and project."""

import os
from contextlib import suppress
from dataclasses import dataclass
from pathlib import Path
from tempfile import gettempdir

from harness.storage.posix_atomic_file_writer import POSIXAtomicFileWriter
from health.config.hc_config_core import find_repository_root

from spec.selected_spec_root_store import SelectedSpecRootStore

"""
solid-name: SpecRootSelection
solid-category: model
solid-description: Identifies the chosen specification tree and whether the caller requested it.
"""


@dataclass(frozen=True)
class SpecRootSelection:
    path: Path
    requested: bool


def spec_session_project(directory: Path) -> Path:
    project = os.environ.get("CLAUDE_PROJECT_DIR")
    return Path(project) if project else (find_repository_root(directory) or directory)


def selected_spec_root_store() -> SelectedSpecRootStore:
    owner = os.getuid()
    directory = Path(gettempdir()) / f"solid-coder-selected-specs-{owner}"
    return SelectedSpecRootStore(directory, owner, POSIXAtomicFileWriter())


def record_spec_root(directory: Path, root: Path) -> None:
    session_id = os.environ.get("CLAUDE_CODE_SESSION_ID", "")
    if session_id:
        with suppress(OSError, RuntimeError, ValueError):
            selected_spec_root_store().record(
                session_id, spec_session_project(directory), root
            )
