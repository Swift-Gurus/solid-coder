"""Selects linkage records from persisted configured workflow runs."""

from collections.abc import Callable
from pathlib import Path

"""
solid-name: ConfiguredDelegationRunEvents
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Identifies starts and accepted delegations from persisted workflow event logs.
"""


class ConfiguredDelegationRunEvents:
    def __init__(self, read_events: Callable[[Path], list[dict]]) -> None:
        self._read_events = read_events

    def started_id(self, directory: Path) -> str:
        (run_id,) = (
            event["run_id"]
            for event in self._read_events(directory / "events.jsonl")
            if event["event"] == "run_started"
        )
        return run_id

    def accepted(self, directory: Path) -> list[dict]:
        return [
            event
            for event in self._read_events(directory / "events.jsonl")
            if event["event"] == "delegation_accepted"
        ]
