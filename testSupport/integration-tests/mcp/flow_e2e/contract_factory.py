"""Assembles the existing flow-engine protocol checks."""

import unittest
from functools import partial
from pathlib import Path

from flow_e2e.artifact_preserver import FlowContractArtifactPreserver
from flow_e2e.capture_factory import FlowContractCaptureFactory
from flow_e2e.classification_case import ClassificationCase
from flow_e2e.classification_preparation import FlowClassificationPreparation
from flow_e2e.classification_prompt_writer import FlowClassificationPromptWriter
from flow_e2e.dynamic_include_assertions import FlowDynamicIncludeAssertions
from flow_e2e.execution import FlowContractExecution
from flow_e2e.metric_assertions import FlowMetricAssertions
from flow_e2e.routing_case_execution import FlowRoutingCaseExecution
from flow_e2e.routing_event_assertions import FlowRoutingEventAssertions
from flow_e2e.step_event_selector import FlowStepEventSelector
from harness.run.event_replayer import EventParser
from hooks.support.hook_utils import solid_coder_project_dir

from testSupport.harness.mcp.mcp_utils import McpConfigProfile
from testSupport.harness.session.live_session_running import LiveSessionRunning
from testSupport.harness.session.profiled.factory import ProfiledLiveSessionFactory
from testSupport.harness.session.protocol_checking import LiveProtocolChecking
from testSupport.harness.session.protocol_verification import LiveProtocolVerification
from testSupport.harness.workflow.event_reader import FlowRunEventReader
from testSupport.harness.workflow.run_pointer_cleaner import RunPointerCleaner
from testSupport.harness.workflow.session_ownership_assertions import (
    FlowSessionOwnershipAssertions,
)

"""
solid-name: FlowEngineContractFactory
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Creates the live flow-engine routing, fan-out and metric verification capabilities.
"""


class FlowEngineContractFactory:
    def make(
        self,
        assertions: unittest.TestCase,
        runner: LiveSessionRunning,
        project_root: Path,
        profile_name: str,
        parent_session_id: str,
        start_tool: str,
        allowed_tools: str,
    ) -> LiveProtocolChecking:
        runs = solid_coder_project_dir(project_root) / "runs"
        session = partial(
            ProfiledLiveSessionFactory().make(
                project_root, runner, McpConfigProfile.GATE_FLOW
            ),
            profile_name,
            project_root=project_root,
            plugin_root=project_root,
            allowed_tools=allowed_tools,
        )
        capture = FlowContractCaptureFactory(
            runs,
            assertions,
            FlowContractArtifactPreserver(
                assertions, FlowRunEventReader(EventParser()).read
            ).preserve,
            FlowSessionOwnershipAssertions(assertions, parent_session_id).verify_events,
        )
        execution = FlowContractExecution(
            assertions, runs, parent_session_id, start_tool, session, capture.make
        )
        package = project_root / ".solid-coder/workflows/test/e2e-test"
        routing_events = FlowRoutingEventAssertions(
            assertions,
            FlowStepEventSelector().select,
            [
                "greet",
                "check_environment",
                "count_words",
                "review.draft_review",
                "review.approve_review",
                "prepare_delegations",
                "delegate",
                "delegate",
            ],
        )
        routing_case = FlowRoutingCaseExecution(execution.run, routing_events.verify)
        prepare = FlowClassificationPreparation(
            package, FlowClassificationPromptWriter().write
        ).prepare
        question = partial(
            prepare,
            ClassificationCase(
                "Is the deployment ready?",
                "question",
                "respond_question",
                "respond_statement",
                "QUESTION CATEGORY SELECTED",
            ),
            routing_case.run,
        )
        statement = partial(
            prepare,
            ClassificationCase(
                "The deployment is ready.",
                "statement",
                "respond_statement",
                "respond_question",
                "STATEMENT CATEGORY SELECTED",
            ),
            routing_case.run,
        )
        dynamic = FlowDynamicIncludeAssertions(
            assertions,
            execution.run,
            project_root
            / ".solid-coder/workflows/test/e2e-dynamic-include/workflow.yaml",
        )
        metrics = FlowMetricAssertions(assertions, execution.run)
        return LiveProtocolVerification(
            {
                "prepare": partial(RunPointerCleaner().clear, runs),
                "question": question,
                "statement": statement,
                "dynamic_include": dynamic.verify,
                "metric": metrics.verify_metric,
                "reducers": metrics.verify_reducers,
            }
        )
