"""Assembles workflow scenario execution from the shared session capabilities."""

import unittest
from collections.abc import Callable
from functools import partial
from pathlib import Path

from harness.run.event_replayer import EventParser
from hooks.support.hook_utils import solid_coder_project_dir

from testSupport.harness.mcp.mcp_utils import McpConfigProfile
from testSupport.harness.session.live_session_running import LiveSessionRunning
from testSupport.harness.session.profiled.factory import ProfiledLiveSessionFactory
from testSupport.harness.workflow.artifact_tree_assertions import ArtifactTreeAssertions
from testSupport.harness.workflow.event_reader import FlowRunEventReader
from testSupport.harness.workflow.live_workflow_scenario import LiveWorkflowScenario
from testSupport.harness.workflow.preserved_live_workflow_run import (
    PreservedLiveWorkflowRun,
)
from testSupport.harness.workflow.preserved_run_ownership_verification import (
    PreservedRunOwnershipVerification,
)
from testSupport.harness.workflow.prompt_formatter import LiveWorkflowPromptFormatter
from testSupport.harness.workflow.run_capture import LiveWorkflowRunCapture
from testSupport.harness.workflow.run_directory_preserver import (
    WorkflowRunDirectoryPreserver,
)
from testSupport.harness.workflow.scenario_execution import (
    LiveWorkflowScenarioExecution,
)
from testSupport.harness.workflow.scenario_wrapper import LiveWorkflowScenarioWrapper
from testSupport.harness.workflow.session_ownership_assertions import (
    FlowSessionOwnershipAssertions,
)

"""
solid-name: LiveWorkflowExecutionFactory
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Creates live workflow scenario execution and evidence verification.
"""


class LiveWorkflowExecutionFactory:
    def make(
        self,
        assertions: unittest.TestCase,
        runner: LiveSessionRunning,
        plugin_root: Path,
        project_root: Path,
        profile_name: str,
        parent_session_id: str,
        allowed_tools: str,
        instruction: Callable[[str, str], str],
    ) -> Callable[[LiveWorkflowScenario], PreservedLiveWorkflowRun]:
        runs_directory = solid_coder_project_dir(project_root) / "runs"
        execute = ProfiledLiveSessionFactory().make(
            plugin_root, runner, McpConfigProfile.GATE_FLOW
        )
        session = partial(
            execute,
            profile_name,
            project_root=project_root,
            plugin_root=plugin_root,
            allowed_tools=allowed_tools,
        )
        capture = LiveWorkflowRunCapture(
            runs_directory,
            assertions,
            WorkflowRunDirectoryPreserver(
                ArtifactTreeAssertions(assertions).verify
            ).preserve,
            PreservedRunOwnershipVerification(
                FlowRunEventReader(EventParser()).read,
                FlowSessionOwnershipAssertions(
                    assertions, parent_session_id
                ).verify_events,
            ).verify,
        )
        return LiveWorkflowScenarioExecution(
            runs_directory,
            partial(LiveWorkflowScenarioWrapper().wrap, project_root=project_root),
            LiveWorkflowPromptFormatter(parent_session_id, instruction).format,
            session,
            capture.capture,
        ).run
