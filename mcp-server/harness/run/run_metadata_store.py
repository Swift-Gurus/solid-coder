"""
solid-name: RunMetadataStore
solid-category: service
solid-spec: [SPEC-031]
solid-description: Provides persistent storage and retrieval of run metadata.
"""

from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

from harness.run.run_metadata import RunMetadata
from harness.run.run_metadata_persisting import RunMetadataPersisting
from harness.storage.atomic_file_replacing import AtomicFileReplacing
from pydantic import TypeAdapter


class RunMetadataStore(RunMetadataPersisting):
    def __init__(self, files: AtomicFileReplacing) -> None:
        self._files = files

    def write(self, run_dir: Path, metadata: RunMetadata) -> None:
        payload = asdict(metadata)
        if metadata.delegation_id is None:
            for key in ("parent_run_id", "delegation_id", "assignment_id"):
                del payload[key]
        self._files.write_replace(
            run_dir / "run-metadata.json", json.dumps(payload).encode()
        )

    def read(self, run_dir: Path) -> RunMetadata:
        return TypeAdapter(RunMetadata).validate_json(
            (run_dir / "run-metadata.json").read_text()
        )
