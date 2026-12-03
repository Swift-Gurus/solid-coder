"""Verifies persisted bindings and parent-to-child links."""

import json
from collections.abc import Callable
from pathlib import Path

from parallel_delegation.child_workflow import DelegationChildWorkflow
from parallel_delegation.project_fixture import DelegationProjectFixture

"""
solid-name: DelegationRunAudit
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Verifies persisted workflow output and binding evidence for a delegated parent run.
"""


class DelegationRunAudit:
    def __init__(
        self,
        project: DelegationProjectFixture,
        parent_id: str,
        read_events: Callable[[Path], list[dict]],
    ) -> None:
        self._read_events = read_events
        self._project = project
        self._parent_id = parent_id

    def parent_events(self) -> list[dict]:
        return self._read_events(self._project.runs / self._parent_id / "events.jsonl")

    def attempt_events(self) -> list[dict]:
        return [
            event
            for event in self.parent_events()
            if event["event"]
            in {"step_attempt_failed", "step_rejected", "step_started"}
        ]

    def assert_bound_work(self, children: list[DelegationChildWorkflow]) -> None:
        assert self._parent_id not in [child.run_id for child in children]
        assert len({child.run_id for child in children}) == len(children)
        received_units = []
        prepared = self._project.prepared
        for child in children:
            assert [step["step_id"] for step in child.started["steps"]] == ["inspect"]
            prompt = child.started["steps"][0]["prompt"]
            assert prepared["review_file"]["content"] in prompt
            assert prepared["source_context"][0]["content"] in prompt
            assert "OnDiskOnly" not in prompt
            directory = self._project.audit_directory(
                self._parent_id, child.delegation_id
            )
            params = json.loads((directory / "run-metadata.json").read_text())["params"]
            for binding in ("review_file", "source_context"):
                assert json.dumps(params[binding], sort_keys=True) == json.dumps(
                    prepared[binding], sort_keys=True
                )
            assert f"Inspect {params['review_unit']['symbol']}." in prompt
            received_units.append(params["review_unit"])
        by_ordinal = sorted(received_units, key=lambda unit: unit["ordinal"])
        assert json.dumps(by_ordinal, sort_keys=True) == json.dumps(
            self._project.units, sort_keys=True
        )

    def assert_completion(self, children: list[DelegationChildWorkflow]) -> None:
        parent_events = self.parent_events()
        assert [
            event["step_id"]
            for event in parent_events
            if event["event"] == "step_completed"
        ].count("prepare") == 1
        assert sum(event["event"] == "run_completed" for event in parent_events) == 1
        assert {
            directory.name
            for directory in (
                self._project.runs / self._parent_id / "logs" / "delegate"
            ).iterdir()
            if directory.is_dir()
        } == {child.delegation_id for child in children}
        for child in children:
            directory = self._project.audit_directory(
                self._parent_id, child.delegation_id
            )
            assert (directory / "workflow.yaml").is_file()
            assert (directory / "run-metadata.json").is_file()
            assert [
                event["run_id"]
                for event in self._read_events(directory / "events.jsonl")
                if event["event"] == "run_completed"
            ] == [child.run_id]
            assert any(
                child.delegation_id in json.dumps(event)
                and child.run_id in json.dumps(event)
                for event in parent_events
            )
