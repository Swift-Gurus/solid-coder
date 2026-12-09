"""Reads the declarations a Code Smells run selected from source."""

import json
from pathlib import Path

from source.analysis.declarations.source_declaration_selection_result import (
    SourceDeclarationSelectionResult,
)

"""
solid-name: SelectedDeclarationReader
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Reads the source-selected declarations recorded in the event log of a rule workflow run.
"""


class SelectedDeclarationReader:
    def __init__(self, project_root: Path) -> None:
        self._project_root = project_root

    def read(self, run_id: str) -> SourceDeclarationSelectionResult:
        events = [
            json.loads(line)
            for line in (self._project_root / "runs" / run_id / "events.jsonl")
            .read_text()
            .splitlines()
        ]
        event = next(
            event
            for event in events
            if event.get("event") == "step_completed"
            and event["step_id"] == "select_declarations"
        )
        return SourceDeclarationSelectionResult.model_validate(event["outputs"])
