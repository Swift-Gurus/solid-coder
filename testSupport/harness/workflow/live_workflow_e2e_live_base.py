"""Provides backend-neutral execution and evidence preservation for live workflows."""

from __future__ import annotations

import sys
import unittest
from collections.abc import Callable
from pathlib import Path
from typing import ClassVar

_HARNESS_DIRECTORY = Path(__file__).resolve().parents[3] / "testSupport/harness"
_MCP_SERVER_DIRECTORY = _HARNESS_DIRECTORY.parents[1] / "mcp-server"
_MCP_HEALTH_CONFIG_DIRECTORY = _MCP_SERVER_DIRECTORY / "health" / "config"
for _directory in (
    _HARNESS_DIRECTORY,
    _MCP_SERVER_DIRECTORY,
    _MCP_HEALTH_CONFIG_DIRECTORY,
):
    if str(_directory) not in sys.path:
        sys.path.insert(0, str(_directory))

from hooks.support.hook_utils import solid_coder_project_dir

from testSupport.harness.session.live_test_base import LiveTestBase
from testSupport.harness.workflow.execution_factory import LiveWorkflowExecutionFactory
from testSupport.harness.workflow.live_workflow_scenario import LiveWorkflowScenario
from testSupport.harness.workflow.preserved_live_workflow_run import (
    PreservedLiveWorkflowRun,
)
from testSupport.harness.workflow.run_pointer_cleaner import RunPointerCleaner

"""
solid-name: LiveWorkflowE2ELiveBase
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Coordinates the selected workflow scenario and its live contract assertions.
"""


class LiveWorkflowE2ELiveBase(LiveTestBase, unittest.TestCase):
    __test__ = False
    MODEL_PROFILE: ClassVar[str]
    PROJECT_ROOT: ClassVar[Path]
    ALLOWED_FLOW_TOOLS: ClassVar[str]
    scenario: LiveWorkflowScenario
    assert_workflow: Callable[[PreservedLiveWorkflowRun], None]

    @property
    def execution_project_root(self) -> Path:
        return self.PROJECT_ROOT

    def setUp(self) -> None:
        RunPointerCleaner().clear(
            solid_coder_project_dir(self.execution_project_root) / "runs"
        )

    def test_workflow_satisfies_its_live_contract(self) -> None:
        self.assert_workflow(self._run_scenario(self.scenario))

    def _run_scenario(self, scenario: LiveWorkflowScenario) -> PreservedLiveWorkflowRun:
        return LiveWorkflowExecutionFactory().make(
            self,
            self.live_session_runner(),
            self.PROJECT_ROOT,
            self.execution_project_root,
            self.MODEL_PROFILE,
            self.parent_session_id,
            self.ALLOWED_FLOW_TOOLS,
            self.flow_execution_instruction,
        )(scenario)
