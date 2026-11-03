"""Assembles catalog protocol execution and evidence checks."""

import unittest
from collections.abc import Callable
from functools import partial
from pathlib import Path

from harness.run.event_replayer import EventParser
from workflow_catalog_e2e.event_assertions import CatalogEventAssertions
from workflow_catalog_e2e.execution import CatalogContractExecution
from workflow_catalog_e2e.project_preparation import CatalogProjectPreparation

from testSupport.harness.mcp.mcp_utils import McpConfigProfile
from testSupport.harness.session.live_session_artifact_scope import (
    LiveSessionArtifactScope,
)
from testSupport.harness.session.live_session_running import LiveSessionRunning
from testSupport.harness.session.profiled.factory import ProfiledLiveSessionFactory
from testSupport.harness.workflow.event_reader import FlowRunEventReader
from testSupport.harness.workflow.session_ownership_assertions import (
    FlowSessionOwnershipAssertions,
)

"""
solid-name: CatalogContractFactory
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Creates selected-backend workflow catalog verification.
"""


class CatalogContractFactory:
    def make(
        self,
        assertions: unittest.TestCase,
        runner: LiveSessionRunning,
        plugin_root: Path,
        profile_name: str,
        parent_session_id: str,
        start_tool: str,
        allowed_tools: str,
    ) -> Callable[[], None]:
        session = partial(
            ProfiledLiveSessionFactory().make(
                plugin_root, runner, McpConfigProfile.GATE_FLOW
            ),
            profile_name,
            prompt=(
                f"# spawned-by: {parent_session_id}\n\n"
                f'Call {start_tool} with flow="e2e-catalog-combined". '
                "Drive its confirm_combined step through flow_next with combined=true until it is done. "
                "Do not edit files or call unrelated tools."
            ),
            artifact_scope=LiveSessionArtifactScope(
                domain="flow-engine", scenario="workflow-catalog"
            ),
            plugin_root=plugin_root,
            allowed_tools=allowed_tools,
        )
        return CatalogContractExecution(
            CatalogProjectPreparation(
                plugin_root
                / "testSupport/integration-tests/mcp/workflow_catalog_e2e/fixtures"
            ).prepare,
            session,
            CatalogEventAssertions(
                assertions,
                FlowRunEventReader(EventParser()).read,
                FlowSessionOwnershipAssertions(
                    assertions, parent_session_id
                ).verify_events,
            ).verify,
        ).run
