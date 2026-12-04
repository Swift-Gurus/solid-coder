"""Stages unit and file rules with a deliberate catalog exclusion."""

from pathlib import Path

import yaml


class DelegationRuleCatalogFixture:
    def __init__(self, template: Path, workflows: Path) -> None:
        self._template = template
        self._workflows = workflows

    def stage(self) -> None:
        entries = (
            ("acceptance-srp", {"scope": "unit"}),
            ("acceptance-ocp", {"scope": "unit"}),
            ("acceptance-file", {"scope": "file"}),
            ("acceptance-excluded", {"auto_include": False}),
        )
        for workflow_id, rule in entries:
            document = yaml.safe_load(self._template.read_text())
            document.update(id=workflow_id, rule=rule)
            measure = document["steps"][0]
            measure["metric_id"] = f"{workflow_id.upper()}-1"
            if rule.get("scope") == "file":
                measure["prompt"] = "File {{params.review_file.content}}"
            path = self._workflows / workflow_id / "workflow.yaml"
            path.parent.mkdir()
            path.write_text(yaml.safe_dump(document, sort_keys=False))
