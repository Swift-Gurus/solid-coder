"""
solid-name: test_flow_search_path_resolver
solid-category: unit-test
solid-spec: [SPEC-031]
solid-description: Verifies project and plugin workflow search paths resolve in precedence order when project context falls back to the process working directory.
"""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str((Path(__file__).resolve().parents[4]) / "mcp-server"))

from harness.path.existing_path_filter import ExistingPathFilter
from harness.path.flow_search_path_resolver import FlowSearchPathResolver
from harness.path.path_checking import PathChecker
from harness.project_context import ProjectDirectory
from harness.workflow.plugin_workflow_search_path_resolver import (
    PluginWorkflowSearchPathResolver,
)
from harness.workflow.project_workflow_search_path_resolver import (
    ProjectWorkflowSearchPathResolver,
)
from hooks.support.hook_utils import _resolve_project_root


class TestFlowSearchPathResolver(unittest.TestCase):
    def test_uses_process_cwd_when_project_environment_is_absent(self):
        with tempfile.TemporaryDirectory() as directory:
            project_root = Path(directory)
            plugin_root = project_root / "plugin"
            project_workflows = project_root / ".solid-coder" / "harness" / "flows"
            plugin_workflows = plugin_root / "workflows"
            project_workflows.mkdir(parents=True)
            plugin_workflows.mkdir(parents=True)
            resolved_project = _resolve_project_root(
                env={},
                cwd_factory=lambda: project_root,
            )
            resolver = FlowSearchPathResolver(
                sources=[
                    ProjectWorkflowSearchPathResolver(
                        ProjectDirectory(path=resolved_project)
                    ),
                    PluginWorkflowSearchPathResolver(plugin_root),
                ],
                path_filter=ExistingPathFilter(PathChecker()),
            )

            paths = resolver.resolve()

            self.assertEqual(paths, [project_workflows, plugin_workflows])

    def test_deduplicates_legacy_root_when_plugin_checkout_is_the_project(self):
        with tempfile.TemporaryDirectory() as directory:
            project_root = Path(directory)
            legacy_root = project_root / ".solid-coder" / "harness" / "flows"
            legacy_root.mkdir(parents=True)
            resolver = FlowSearchPathResolver(
                sources=[
                    ProjectWorkflowSearchPathResolver(
                        ProjectDirectory(path=project_root)
                    ),
                    PluginWorkflowSearchPathResolver(project_root),
                ],
                path_filter=ExistingPathFilter(PathChecker()),
            )

            paths = resolver.resolve()

            self.assertEqual(paths, [legacy_root])


if __name__ == "__main__":
    unittest.main()
