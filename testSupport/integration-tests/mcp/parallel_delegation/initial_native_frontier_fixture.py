"""Stages one native offer beside ordinary work at a workflow's initial frontier."""

from pathlib import Path

import yaml
from parallel_delegation.linked_delegation_case import LinkedDelegationCase

"""
solid-name: InitialNativeFrontierFixture
solid-category: test-support
solid-spec: [SPEC-080]
solid-description: Runs the initial delegated frontier through the configured production response renderer.
"""


class InitialNativeFrontierFixture:
    def __init__(self, project: Path, *, plain: bool) -> None:
        self._case = LinkedDelegationCase(project, isolated=True)
        config = project / ".solid-coder/config.toml"
        config.write_text(
            '[feature_flags]\nflow_submission_format = "flat_array"\n'
            f"flow_plain_text_response = {str(plain).lower()}\n"
        )
        workflow = project / ".solid-coder/workflows/parent/workflow.yaml"
        document = yaml.safe_load(workflow.read_text())
        document["steps"] = [
            {
                "include": {"workflow": "acceptance-review-rule"},
                "as": "worker",
                "delegate": "subagent",
            },
            {"id": "local", "prompt": "Work on the parent independently."},
        ]
        workflow.write_text(yaml.safe_dump(document, sort_keys=False))

    def start(self) -> str:
        result = self._case.parent.exchange(
            "flow_start", {"flow": "acceptance-review-parent", "isolated": True}
        )["result"]
        assert not result.get("isError"), result
        return result["content"][0]["text"]

    def initialization_instructions(self) -> str:
        return self._case.parent.request("initialize", {})["result"]["instructions"]
