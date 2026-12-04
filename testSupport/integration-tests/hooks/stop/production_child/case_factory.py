"""Assembles existing workflow and capture capabilities for Stop verification."""

import unittest
from functools import partial
from pathlib import Path
from string import Template

from harness.project_context import ProjectDirectory
from harness.run.active_run_location_assembler import ActiveRunLocationAssembler
from harness.run.active_run_locator import ActiveRunLocator
from harness.run.active_run_pointer_store import ActiveRunPointerStore
from harness.run.flow_run_orchestrator_factory import FlowRunOrchestratorFactory
from harness.run.runs_base_dir_resolver import RunsBaseDirResolver
from harness.session.static_session_id_reader import StaticSessionIdReader
from hooks.support.hook_utils import solid_coder_project_dir
from production_child.case import ProductionStopCase
from transition_enforcement.assertion_factory import StopGateAssertionFactory

from testSupport.harness.workflow.artifact_tree_assertions import ArtifactTreeAssertions
from testSupport.harness.workflow.run_directory_preserver import (
    WorkflowRunDirectoryPreserver,
)

"""
solid-name: ProductionStopCaseFactory
solid-category: unit-test
solid-description: Constructs isolated production-child stopping scenarios.
"""


class ProductionStopCaseFactory:
    def make(
        self, assertions: unittest.TestCase, plugin: Path, project: Path
    ) -> ProductionStopCase:
        runs = RunsBaseDirResolver(
            project_dir_fn=partial(solid_coder_project_dir, project)
        )
        return ProductionStopCase(
            flow=FlowRunOrchestratorFactory(
                base_dir_resolver=runs,
                plugin_root=plugin,
                project_directory=ProjectDirectory(path=project),
                session_reader=StaticSessionIdReader("stop-test-parent"),
            ).build(),
            workflow=str(
                plugin
                / "testSupport/integration-tests/hooks/stop/transition_enforcement/fixtures/fixture-1/workflow.yaml"
            ),
            instruction=Template(
                (
                    plugin
                    / "testSupport/integration-tests/hooks/stop/production_child/fixtures/fixture-1/instruction.md"
                ).read_text()
            ),
            locator=ActiveRunLocator(
                runs, ActiveRunPointerStore(), ActiveRunLocationAssembler()
            ),
            preserve=WorkflowRunDirectoryPreserver(
                ArtifactTreeAssertions(assertions).verify
            ).preserve,
            assertions_for=partial(StopGateAssertionFactory().make, assertions, True),
        )
