"""Stages a workflow's initial frontier with a local task and a native offer."""

from pathlib import Path

import yaml

"""
solid-name: InitialNativeFrontierConfiguration
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Configures native and local work in the initial workflow frontier.
"""


class InitialNativeFrontierConfiguration:
    def write(self, project: Path, *, plain: bool, parallel: bool = False) -> None:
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
                **({"execution": {"mode": "parallel"}} if parallel else {}),
            },
            {"id": "local", "prompt": "Work on the parent independently."},
        ]
        workflow.write_text(yaml.safe_dump(document, sort_keys=False))
