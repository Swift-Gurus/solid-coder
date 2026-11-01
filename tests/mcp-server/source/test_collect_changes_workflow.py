"""Tests source change collection through the flow-engine operation boundary."""

from __future__ import annotations

import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

_REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(_REPOSITORY_ROOT / "mcp-server"))
sys.path.insert(
    0, str(Path(__file__).resolve().parents[3] / "testSupport/harness/flow_engine")
)

from harness.project_context import ProjectDirectory
from harness.support.operation_workflow_integration_driver import (
    OperationWorkflowIntegrationDriver,
)
from source.source_operation_registrations_factory import (
    SourceOperationRegistrationsFactory,
)

from testSupport.shared.git_fixture.git_command_runner import GitCommandRunner
from testSupport.shared.git_fixture.git_working_tree_fixture import (
    GitWorkingTreeFixture,
)
from testSupport.shared.git_fixture.working_tree_files import WorkingTreeFiles

"""
solid-name: TestCollectChangesWorkflow
solid-category: unit-test
solid-description: Verifies source-change collection before dependent workflow processing.
"""


class TestCollectChangesWorkflow(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.project_root = Path(temporary.name)
        GitWorkingTreeFixture(self.project_root).initialize()
        self.git = GitCommandRunner(self.project_root)
        self.files = WorkingTreeFiles(self.project_root)
        self.files.write("Feature.swift", "struct Feature {}\n")
        self.git.run("add", ".")
        self.git.run("commit", "-m", "initial")
        self.driver = OperationWorkflowIntegrationDriver(
            project_root=self.project_root,
            registrations=SourceOperationRegistrationsFactory(
                project_directory=ProjectDirectory(path=self.project_root),
            ).make(),
        )

    def test_collects_changes_before_returning_the_dependent_agent_step(self) -> None:
        self.files.write(
            "Feature.swift",
            "struct Feature {\n    let title: String\n}\n",
        )
        self.driver.write_workflow(
            textwrap.dedent(
                """
                name: collect-source-changes
                max_turns: 5
                steps:
                  - id: collect
                    type: operation
                    operation: source.collect_changes
                    with:
                      project_root: "{{params.project_root}}"
                  - id: review
                    depends_on: [collect]
                    prompt: "Review these changes: {{steps.collect.outputs.files}}"
                """
            )
        )

        started = self.driver.start(params={"project_root": str(self.project_root)})

        self.assertIsNone(started.error, started.error)
        self.assertEqual([step.step_id for step in started.steps], ["review"])
        self.assertIn("Feature.swift", started.steps[0].prompt)
        self.assertIn("modified", started.steps[0].prompt)


if __name__ == "__main__":
    unittest.main()
