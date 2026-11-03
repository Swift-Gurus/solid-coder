"""Constructs co-located metric protocol checks using shared execution."""

import unittest
from collections.abc import Callable
from functools import partial
from pathlib import Path

from co_located_metric_e2e.execution import CoLocatedMetricExecution
from co_located_metric_e2e.metric_assertions import CoLocatedMetricAssertions
from harness.run.event_replayer import EventParser
from hooks.support.hook_utils import solid_coder_project_dir

from testSupport.harness.session.live_session_running import LiveSessionRunning
from testSupport.harness.session.protocol_checking import LiveProtocolChecking
from testSupport.harness.session.protocol_verification import LiveProtocolVerification
from testSupport.harness.workflow.event_reader import FlowRunEventReader
from testSupport.harness.workflow.execution_factory import LiveWorkflowExecutionFactory
from testSupport.harness.workflow.run_pointer_cleaner import RunPointerCleaner

"""
solid-name: CoLocatedMetricContractFactory
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Creates selected-backend metric derivation checks.
"""


class CoLocatedMetricContractFactory:
    def make(
        self,
        assertions: unittest.TestCase,
        runner: LiveSessionRunning,
        root: Path,
        profile_name: str,
        parent: str,
        allowed_tools: str,
        instruction: Callable[[str, str], str],
    ) -> LiveProtocolChecking:
        execute = CoLocatedMetricExecution(
            LiveWorkflowExecutionFactory().make(
                assertions,
                runner,
                root,
                root,
                profile_name,
                parent,
                allowed_tools,
                instruction,
            ),
            FlowRunEventReader(EventParser()).read,
            partial(RunPointerCleaner().clear, solid_coder_project_dir(root) / "runs"),
        )
        checks = CoLocatedMetricAssertions(
            assertions,
            execute.run,
            root
            / "testSupport/integration-tests/mcp/co_located_metric_e2e/fixtures/fixture-1/workflow.yaml",
            root
            / "testSupport/mcp-server/harness/aggregate/fixtures/co-located-metrics/workflow.yaml",
        )
        return LiveProtocolVerification(
            {"simple": checks.verify_simple, "combined": checks.verify_combined}
        )
