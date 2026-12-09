"""Reads the contract members an LSP run prepared from source."""

import json
from pathlib import Path

from source.analysis.matching.source_contract_members import SourceContractMembers

"""
solid-name: LspContractMembersReader
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Reads the contract members recorded by the contract preparation step in the event log of an LSP run.
"""


class LspContractMembersReader:
    def __init__(self, project_root: Path) -> None:
        self._project_root = project_root

    def read(self, run_id: str) -> SourceContractMembers:
        events = [
            json.loads(line)
            for line in (self._project_root / "runs" / run_id / "events.jsonl")
            .read_text(encoding="utf-8")
            .splitlines()
            if line.strip()
        ]
        event = next(
            event
            for event in events
            if event.get("event") == "step_completed"
            and event["step_id"] == "prepare_contract_members"
        )
        return SourceContractMembers.model_validate(event["outputs"])
