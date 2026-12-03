"""Drives bundled review workflows with the same deterministic model submissions."""

import json
from pathlib import Path

from hooks.support.hook_utils import solid_coder_project_dir
from parallel_delegation.linked_flow_process import LinkedFlowProcess

from testSupport.harness.workflow.bundled_review_rule_policy_writer import (
    BundledReviewRulePolicyWriter,
)
from testSupport.shared.git_fixture.git_working_tree_fixture import (
    GitWorkingTreeFixture,
)

"""
solid-name: BundledReviewParityCase
solid-category: test-support
solid-spec: [SPEC-080]
solid-description: Runs the actual bundled inline and parallel review against the same prospective source and deterministic rule responses.
"""


class BundledReviewParityCase:
    def __init__(self, project: Path, repository: Path, *, empty: bool = False) -> None:
        project.mkdir()
        GitWorkingTreeFixture(project).initialize()
        BundledReviewRulePolicyWriter(repository, project).write_only(
            ("frontmatter", "srp")
        )
        (project / ".solid-coder/config.toml").write_text(
            "[feature_flags]\nflow_plain_text_response = false\n"
            '[flow_engine]\nparallel_delegate = "subagent"\n'
        )
        self._parent = LinkedFlowProcess(project, "bundle-parity")
        self._runs = solid_coder_project_dir(project) / "runs" / "subagents"
        self._project = project
        self.target = project / "Prospective.swift"
        self.prospective = (
            "// An empty file has no review units.\n"
            if empty
            else "enum Twin { struct Nested { func prospectOnly() {} } }\n"
            "enum Twin { struct Nested { func prospectOnly() {} } }\n"
        )
        self.delegated_starts: list[dict] = []

    def run_inline(self) -> tuple[dict, list[dict]]:
        started = self._begin("solid-file-review")
        self._drive(self._parent, started)
        return self._result(started["run_id"])

    def run_parallel(self, damage: str | None = None) -> tuple[dict, list[dict]]:
        parent = self._begin("solid-file-review-parallel")
        for offer in reversed(parent["delegations"]):
            self._complete_rule(offer)
            if offer["arguments"]["flow"] == "frontmatter" and damage is not None:
                artifact = (
                    self._runs
                    / parent["run_id"]
                    / "logs/delegate"
                    / offer["arguments"]["delegation_id"]
                    / "results/review/result.json"
                )
                self._damage(damage, artifact)
        settled = self._parent.call("flow_next", {"run_id": parent["run_id"]})
        if damage is not None:
            assert settled["status"] == "waiting", settled
            (retry,) = settled["delegations"]
            self._complete_rule(retry)
            settled = self._parent.call("flow_next", {"run_id": parent["run_id"]})
        assert settled["status"] == "done", settled
        return self._result(parent["run_id"])

    def _complete_rule(self, offer: dict) -> None:
        worker = LinkedFlowProcess(self._project, offer["arguments"]["delegation_id"])
        started = worker.call("flow_start", offer["arguments"])
        self.delegated_starts.append(started)
        self._drive(worker, started)

    def _damage(self, damage: str, artifact: Path) -> None:
        if damage == "corrupt":
            artifact.write_text("{")
        else:
            artifact.unlink()
            if damage == "directory":
                artifact.mkdir()

    def _begin(self, flow: str) -> dict:
        return self._parent.call(
            "flow_start",
            {
                "flow": flow,
                "isolated": True,
                "params": {
                    "target": {
                        "kind": "text",
                        "virtual_path": str(self.target),
                        "text": self.prospective,
                    },
                    "context_sources": [],
                },
            },
        )

    def _drive(self, endpoint: LinkedFlowProcess, started: dict) -> None:
        current = started
        for _ in range(12):
            if current["status"] == "done":
                return
            assert current["steps"], current
            current = endpoint.call(
                "flow_next",
                {
                    "run_id": started["run_id"],
                    "outputs": {
                        step["instance_id"]: self._submission(step["step_id"])
                        for step in current["steps"]
                    },
                },
            )
        raise AssertionError(f"Review did not finish: {current}")

    def _submission(self, step_id: str) -> dict:
        name = step_id.rsplit(".", 1)[-1]
        actions = [
            {
                "method": "prospectOnly",
                "action": action,
                "is_lifecycle": False,
                "reasoning": "Synthetic observed responsibility.",
                "evidence": "func prospectOnly() {}",
            }
            for action in ("read", "write", "validate", "publish", "collect", "count")
        ]
        return {
            "classify_actions": {"actions": actions},
            "classify_variable_usage": {"method_variable_usage": []},
            "classify_stakeholders": {"stakeholders": []},
            "classify_exception": {
                "is_exception": False,
                "additional_info": {
                    "reasoning": "This synthetic unit is not a facade.",
                    "evidence": "struct Twin",
                },
            },
        }[name]

    def _result(self, run_id: str) -> tuple[dict, list[dict]]:
        directory = self._runs / run_id
        report = json.loads((directory / "results/review/result.json").read_text())
        return report, [
            json.loads(line)
            for line in (directory / "events.jsonl").read_text().splitlines()
        ]
