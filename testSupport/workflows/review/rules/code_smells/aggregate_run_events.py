"""Reads the persisted events of an aggregate rule run."""

import json
from pathlib import Path

"""
solid-name: AggregateRunEvents
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Reads the persisted flow events of one run directory as decoded records.
"""


class AggregateRunEvents:
    def __init__(self, run_directory: Path) -> None:
        self._run_directory = run_directory

    def read(self) -> list[dict]:
        return [
            json.loads(line)
            for line in (self._run_directory / "events.jsonl").read_text().splitlines()
        ]
