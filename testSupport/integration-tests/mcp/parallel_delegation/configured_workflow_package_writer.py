"""Persists synthetic workflow definitions as project-local packages."""

from pathlib import Path

import yaml

"""
solid-name: ConfiguredWorkflowPackageWriter
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Installs independently loadable workflow packages for configured integration tests.
"""


class ConfiguredWorkflowPackageWriter:
    def __init__(self, project: Path) -> None:
        self._project = project

    def write(self, flow: str, steps: list[dict]) -> None:
        package = self._project / ".solid-coder/workflows" / flow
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
