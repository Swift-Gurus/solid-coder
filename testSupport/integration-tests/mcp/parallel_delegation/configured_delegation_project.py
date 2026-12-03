"""Creates synthetic workflow packages for the configured-host protocol contract."""

import json
from pathlib import Path
from unittest.mock import patch

import yaml
from hooks.support.hook_utils import solid_coder_project_dir
from parallel_delegation.linked_flow_process import LinkedFlowProcess

from testSupport.harness.principle.models import ModelProfile

"""
solid-name: ConfiguredDelegationProject
solid-category: test-support
solid-spec: [SPEC-080]
solid-description: Isolates authored parent, coordinator, and child workflows for the configured native-host acceptance case.
"""


class ConfiguredDelegationProject:
    def __init__(self, workspace: Path, profile: ModelProfile, mode: str) -> None:
        self.project = workspace / "project"
        self.state_home = workspace / "state"
        self.state_home.mkdir()
        self.environment = {
            "HOME": str(self.state_home),
            "CLAUDE_PROJECT_DIR": str(self.project),
        }
        with patch.dict("os.environ", self.environment):
            self.runs = solid_coder_project_dir(self.project) / "runs"
        self._preparation = LinkedFlowProcess(
            self.project, "live-delegation", environment=self.environment
        )
        for name in ("alpha", "beta"):
            self._write(
                name,
                [
                    self._task("begin", f"Return ready=true to begin {name}."),
                    {
                        **self._task("finish", f"Return ready=true to finish {name}."),
                        "depends_on": ["begin"],
                    },
                ],
            )
        if mode == "probe":
            self._write(
                "delegation-parent",
                [self._task("prepare", "Return ready=true for this probe.")],
            )
        elif mode == "nested":
            self._write("coordinator", self._fanout(("alpha", "beta"), "subagent"))
            self._write("delegation-parent", self._fanout(("coordinator",), "session"))
        else:
            self._write("delegation-parent", self._fanout(("alpha", "beta"), mode))
        config = self.project / ".solid-coder/config.toml"
        llm = profile.llm
        config.write_text(
            "[llm]\n"
            f"backend = {json.dumps(llm['backend'])}\n"
            f"model = {json.dumps(llm['model'])}\n"
            f"timeout = {min(llm['timeout'], 120)}\n"
            "[flow_engine]\nmax_parallel_sessions = 2\n"
            "[feature_flags]\nflow_plain_text_response = false\n"
        )

    def begin(self) -> dict:
        return self._preparation.call(
            "flow_start", {"flow": "delegation-parent", "isolated": True}
        )

    def _fanout(self, children: tuple[str, ...], mode: str) -> list[dict]:
        return [
            self._task(
                "prepare", "Return ready=true to authorize this synthetic batch."
            ),
            *[
                {
                    "include": {"workflow": child},
                    "as": child,
                    "delegate": mode,
                    "depends_on": ["prepare"],
                }
                for child in children
            ],
            {
                **self._task(
                    "independent", "Return ready=true for independent parent work."
                ),
                "depends_on": ["prepare"],
            },
            {
                **self._task(
                    "report", "Return ready=true to finish this synthetic batch."
                ),
                "depends_on": [*children, "independent"],
            },
        ]

    def _task(self, step_id: str, prompt: str) -> dict:
        return {
            "id": step_id,
            "prompt": prompt,
            "outputs": [
                {"name": "ready", "type": "data", "schema": {"type": "boolean"}}
            ],
        }

    def _write(self, flow: str, steps: list[dict]) -> None:
        package = self.project / ".solid-coder/workflows" / flow
        package.mkdir(parents=True)
        (package / "workflow.yaml").write_text(
            yaml.safe_dump(
                {
                    "id": flow,
                    "name": flow,
                    "max_turns": 12,
                    "steps": steps,
                },
                sort_keys=False,
            )
        )
