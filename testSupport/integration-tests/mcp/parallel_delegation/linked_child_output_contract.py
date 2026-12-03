from pathlib import Path

import yaml

"""
solid-name: LinkedChildOutputContract
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Changes a child workflow's declared output contract for retry verification.
"""


class LinkedChildOutputContract:
    def change_child_output_contract(self, project: Path) -> None:
        workflow = project / ".solid-coder/workflows/rule/workflow.yaml"
        document = yaml.safe_load(workflow.read_text())
        document["outputs"][0]["schema"] = {"type": "integer"}
        workflow.write_text(yaml.safe_dump(document, sort_keys=False))
