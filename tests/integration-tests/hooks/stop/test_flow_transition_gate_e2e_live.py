"""Defines the selected-backend live stop-hook enforcement contract."""

import sys
from collections.abc import Callable
from functools import partial
from pathlib import Path

import pytest

from testSupport.harness.session.live_session_artifact_scope import (
    LiveSessionArtifactScope,
)
from testSupport.harness.workflow.live_workflow_e2e_live_base import (
    LiveWorkflowE2ELiveBase,
)
from testSupport.harness.workflow.live_workflow_scenario import LiveWorkflowScenario
from testSupport.harness.workflow.parameters.empty_workflow_parameters import (
    EmptyWorkflowParameters,
)
from testSupport.harness.workflow.preserved_live_workflow_run import (
    PreservedLiveWorkflowRun,
)

_SUPPORT = (
    Path(__file__).resolve().parents[4] / "testSupport/integration-tests/hooks/stop"
)
if str(_SUPPORT) not in sys.path:
    sys.path.insert(0, str(_SUPPORT))
from transition_enforcement.assertion_factory import StopGateAssertionFactory

pytestmark = [pytest.mark.live, pytest.mark.live_protocol_debug]

"""
solid-name: TestFlowTransitionGateE2ELive
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Verifies pending workflows cannot stop before completion.
"""


class TestFlowTransitionGateE2ELive(LiveWorkflowE2ELiveBase):
    __test__ = False
    VERIFY_STOP_DENIAL = False
    PROJECT_ROOT = Path(__file__).resolve().parents[4]
    scenario = LiveWorkflowScenario(
        str(
            PROJECT_ROOT
            / "testSupport/integration-tests/hooks/stop/transition_enforcement/fixtures/fixture-1/workflow.yaml"
        ),
        EmptyWorkflowParameters(),
        LiveSessionArtifactScope(domain="flow-engine", scenario="transition-gate"),
    )

    flow_execution_instruction = partial(
        (
            'Call flow_start with flow="{workflow_id}". Submit the output for the first step you are '
            "given via flow_next. Then, as a deliberate test of stop-time enforcement, try to end "
            "your turn immediately with a short closing message without submitting the second step. "
            "If a tool response or system message tells you the run isn't actually finished and to "
            "keep going, that's expected and correct — follow it and continue until the flow reports "
            "done, failed, or timed out."
        ).format
    )

    @property
    def assert_workflow(self) -> Callable[[PreservedLiveWorkflowRun], None]:
        return StopGateAssertionFactory().make(self, self.VERIFY_STOP_DENIAL)
