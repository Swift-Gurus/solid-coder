"""Stages a group with distinct prerequisites on its delegated members."""

from pathlib import Path

import yaml

"""
solid-name: ParallelReadinessWorkflow
solid-category: unit-test
solid-spec: [SPEC-081]
solid-description: Stages a parallel boundary with a second prerequisite and group-local automatic work.
"""


class ParallelReadinessWorkflow:
    def stage(self, project: Path) -> None:
        path = project / "workflows" / "parent" / "workflow.yaml"
        workflow = yaml.safe_load(path.read_text())
        group = workflow["steps"][1]["steps"]
        group.extend(
            [
                {
                    **group[0],
                    "as": "reviews_later",
                    "depends_on": ["prepare", "prepare_summary"],
                },
                {
                    "id": "group_command",
                    "type": "command",
                    "depends_on": ["reviews", "reviews_later"],
                    "command": """printf '%s\\n' '{"checked": true}'""",
                    "outputs": [
                        {
                            "name": "checked",
                            "type": "data",
                            "schema": {"type": "boolean"},
                        }
                    ],
                },
            ]
        )
        path.write_text(yaml.safe_dump(workflow, sort_keys=False))
