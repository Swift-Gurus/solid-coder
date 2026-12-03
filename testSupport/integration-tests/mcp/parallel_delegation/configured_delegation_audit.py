"""Checks overlap, ancestry, and run routing from configured host artifacts."""

import json
from pathlib import Path

"""
solid-name: ConfiguredDelegationAudit
solid-category: test-support
solid-spec: [SPEC-080]
solid-description: Correlates isolated run identities with ordered native starts, independently advanced steps, and immediate-owner logs.
"""


class ConfiguredDelegationAudit:
    def events(self, directory: Path) -> list[dict]:
        return [
            json.loads(line)
            for line in (directory / "events.jsonl").read_text().splitlines()
        ]

    def verify(self, owner: Path, mode: str) -> None:
        assert self.events(owner)[-1]["event"] == "run_completed"
        owners = self._children(owner)
        if mode == "nested":
            assert len(owners) == 1
            owner = owners[0]
            assert self.events(owner)[-1]["event"] == "run_completed"
        children = self._children(owner)
        assert len(children) == 2
        histories = [self.events(child) for child in children]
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
        ] == [["begin", "finish"], ["begin", "finish"]]

    def _children(self, owner: Path) -> list[Path]:
        owner_events = self.events(owner)
        accepted = [
            event for event in owner_events if event["event"] == "delegation_accepted"
        ]
        children = []
        for record in accepted:
            location = owner / record["log_dir"]
            metadata = json.loads((location / "run-metadata.json").read_text())
            assert metadata["parent_run_id"] == record["run_id"]
            assert metadata["delegation_id"] == record["delegation_id"]
            assert [
                event["run_id"]
                for event in self.events(location)
                if event["event"] == "run_started"
            ] == [record["child_run_id"]]
            children.append(location)
        return children
