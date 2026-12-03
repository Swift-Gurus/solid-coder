"""Stages a linked delegation with prepared values and isolated process clients."""

import json
import shutil
from pathlib import Path

import yaml
from harness.delegation.delegation_attempt_policy import DELEGATION_MAX_ATTEMPTS
from harness.delegation.delegation_journal_factory import DelegationJournalFactory
from hooks.support.hook_utils import solid_coder_project_dir
from parallel_delegation.linked_flow_process import LinkedFlowProcess
from parallel_delegation.project_fixture import DelegationProjectFixture

"""
solid-name: LinkedDelegationCase
solid-category: test-support
solid-spec: [SPEC-080]
solid-description: Stages a parent prepared-input workflow and observes its linked run files across server restarts.
"""


class LinkedDelegationCase:
    def __init__(
        self,
        project: Path,
        *,
        isolated: bool,
        selector: str | None = "subagent",
        parallel_group: bool = False,
        worker_setting: str | None = "session",
        nested: bool = False,
        host: dict | None = None,
    ) -> None:
        self.project = DelegationProjectFixture(
            project,
            selector,
            parallel_group=parallel_group,
            batch=True,
            batch_label="{{item.label}}",
            nested=nested,
        )
        self.configure(project, worker_setting)
        shutil.move(project / "workflows", project / ".solid-coder/workflows")
        self.isolated = isolated
        self.parent = LinkedFlowProcess(project, "parent", host)
        self.root = solid_coder_project_dir(project) / "runs"

    def admit(self) -> tuple[str, list[dict]]:
        started = self.parent.call(
            "flow_start",
            {"flow": "acceptance-review-parent", "isolated": self.isolated},
        )
        parent_id = started["run_id"]
        submitted = self.parent.call(
            "flow_next",
            {
                **({"run_id": parent_id} if self.isolated else {}),
                "outputs": {started["steps"][0]["instance_id"]: self.project.prepared},
            },
        )
        assert [step["step_id"] for step in submitted["steps"]] == ["prepare_summary"]
        return parent_id, [
            offer["arguments"] for offer in submitted.get("delegations", [])
        ]

    def acknowledge(self, parent_id: str) -> dict:
        current = self.parent.call("flow_next", {"run_id": parent_id})
        return self.parent.call(
            "flow_next",
            {
                "run_id": parent_id,
                "outputs": {current["steps"][0]["instance_id"]: {"heading": "Review"}},
            },
        )

    def complete_child(self, offer: dict, *, finding: str = "Observed") -> str:
        worker = LinkedFlowProcess(self.project.root, "worker")
        started = worker.call("flow_start", offer)
        run_id = started["run_id"]
        next_step = worker.call(
            "flow_next",
            {
                "run_id": run_id,
                "outputs": {started["steps"][0]["instance_id"]: {"finding": finding}},
            },
        )
        finished = worker.call(
            "flow_next",
            {
                "run_id": run_id,
                "outputs": {next_step["steps"][0]["instance_id"]: {"accepted": True}},
            },
        )
        assert finished["status"] == "done"
        return run_id

    def exhaust(self, parent: str, offer: dict, *, reason: str) -> dict:
        journal = DelegationJournalFactory().make()
        stable_id = offer["delegation_id"]
        attempt = offer
        result = {}
        for generation in range(1, DELEGATION_MAX_ATTEMPTS + 1):
            assert journal.failed(self.root, attempt["delegation_id"], reason)
            result = self.parent.call("flow_next", {"run_id": parent})
            if generation < DELEGATION_MAX_ATTEMPTS:
                retry = next(
                    record
                    for record in journal.owned_by(self.root, parent)
                    if record.assignment.assignment_id == stable_id
                )
                attempt = {**offer, "delegation_id": retry.attempt.delegation_id}
        return result

    def change_child_output_contract(self) -> None:
        workflow = self.project.root / ".solid-coder/workflows/rule/workflow.yaml"
        document = yaml.safe_load(workflow.read_text())
        document["outputs"][0]["schema"] = {"type": "integer"}
        workflow.write_text(yaml.safe_dump(document, sort_keys=False))

    def parent_dir(self, parent_id: str) -> Path:
        runs = self.root / "subagents" if self.isolated else self.root
        return runs / parent_id

    def events(self, directory: Path) -> list[dict]:
        return [
            json.loads(line)
            for line in (directory / "events.jsonl").read_text().splitlines()
        ]

    def configure(self, project: Path, worker_setting: str | None = None) -> None:
        config = project / ".solid-coder/config.toml"
        config.parent.mkdir(parents=True)
        flags = '[llm]\nbackend = "local"\n[feature_flags]\nflow_plain_text_response = false\n'
        engine = (
            f'[flow_engine]\nparallel_delegate = "{worker_setting}"\n'
            if worker_setting is not None
            else ""
        )
        config.write_text(flags + engine)
