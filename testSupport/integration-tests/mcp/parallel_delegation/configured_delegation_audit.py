"""Checks overlap, ancestry, and run routing from configured host artifacts."""

import json
from collections.abc import Callable
from pathlib import Path

from parallel_delegation.configured_delegation_run_events import (
    ConfiguredDelegationRunEvents,
)

"""
solid-name: ConfiguredDelegationAudit
solid-category: test-support
solid-spec: [SPEC-080]
solid-description: Correlates isolated run identities with ordered native starts, independently advanced steps, and immediate-owner logs.
"""


class ConfiguredDelegationAudit:
    def __init__(
        self,
        read_events: Callable[[Path], list[dict]],
        run_events: ConfiguredDelegationRunEvents,
    ) -> None:
        self._read_events = read_events
        self._run_events = run_events

    def verify(self, owner: Path, mode: str) -> None:
        assert self._read_events(owner / "events.jsonl")[-1]["event"] == "run_completed"
        owners = self.children(owner)
        if mode == "nested":
            assert len(owners) == 1
            owner = owners[0]
            assert (
                self._read_events(owner / "events.jsonl")[-1]["event"]
                == "run_completed"
            )
        children = self.children(owner)
        assert len(children) == 2
        histories = [self._read_events(child / "events.jsonl") for child in children]
        starts = [
            next(event["ts"] for event in history if event["event"] == "run_started")
            for history in histories
        ]
        completions = [
            next(event["ts"] for event in history if event["event"] == "run_completed")
            for history in histories
        ]
        assert max(starts) < min(completions)
        assert [
            [
                event["step_id"]
                for event in history
                if event["event"] == "step_completed"
            ]
            for history in histories
        ] == [["begin", "rendezvous", "finish"], ["begin", "rendezvous", "finish"]]

    def children(self, owner: Path) -> list[Path]:
        children = []
        for record in self._run_events.accepted(owner):
            location = owner / record["log_dir"]
            metadata = json.loads((location / "run-metadata.json").read_text())
            assert metadata["parent_run_id"] == record["run_id"]
            assert metadata["delegation_id"] == record["delegation_id"]
            assert self._run_events.started_id(location) == record["child_run_id"]
            children.append(location)
        return children
