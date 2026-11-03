"""Constructs the isolated flow-session scoping contract."""

import unittest
from collections.abc import Callable
from functools import partial
from pathlib import Path

from flow_session_scoping.execution import FlowScopingExecution
from flow_session_scoping.ownership_assertions import FlowScopingOwnershipAssertions
from harness.run.event_replayer import EventParser
from hooks.support.hook_utils import solid_coder_project_dir

from testSupport.harness.mcp.mcp_utils import McpConfigProfile
from testSupport.harness.session.live_session_artifact_scope import (
    LiveSessionArtifactScope,
)
from testSupport.harness.session.live_session_running import LiveSessionRunning
from testSupport.harness.session.profiled.factory import ProfiledLiveSessionFactory
from testSupport.harness.workflow.event_reader import FlowRunEventReader
from testSupport.harness.workflow.run_pointer_cleaner import RunPointerCleaner

"""
solid-name: FlowScopingContractFactory
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Creates isolated session scoping checks with the selected backend.
"""


class FlowScopingContractFactory:
    def make(
        self,
        assertions: unittest.TestCase,
        runner: LiveSessionRunning,
        project_root: Path,
        profile_name: str,
        parent_session_id: str,
        start_tool: str,
        allowed_tools: str,
    ) -> Callable[[], None]:
        runs = solid_coder_project_dir(project_root) / "runs"
        execute = ProfiledLiveSessionFactory().make(
            project_root, runner, McpConfigProfile.GATE_FLOW
        )
        session = partial(
            execute,
            profile_name,
            prompt=(
                f"# spawned-by: {parent_session_id}\n\n"
                f'Call {start_tool} exactly once with flow="e2e-test". '
                "Immediately stop after that tool returns; do not call another tool."
            ),
            artifact_scope=LiveSessionArtifactScope(
                domain="flow-engine", scenario="session-scoping"
            ),
            project_root=project_root,
            plugin_root=project_root,
            allowed_tools=allowed_tools,
        )
        return FlowScopingExecution(
            runs,
            partial(RunPointerCleaner().clear, runs),
            session,
            FlowScopingOwnershipAssertions(
                assertions, runs, FlowRunEventReader(EventParser()).read
            ).verify,
        ).run
