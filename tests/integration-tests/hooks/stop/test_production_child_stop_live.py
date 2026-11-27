"""Defines the default Codex production-child Stop enforcement contract."""

import sys
import tempfile
import unittest
from pathlib import Path

import pytest

_ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(_ROOT / "testSupport/integration-tests/hooks/stop"))

from production_child.case_factory import ProductionStopCaseFactory
from production_child.session_factory import ProductionStopSessionFactory

from testSupport.harness.mcp.mcp_utils import McpConfigProfile
from testSupport.harness.session.live_session_artifact_scope import (
    LiveSessionArtifactScope,
)
from testSupport.harness.session.profiled.factory import ProfiledLiveSessionFactory

pytestmark = [pytest.mark.live, pytest.mark.live_protocol_debug]


"""
solid-name: TestProductionChildStopLive
solid-category: unit-test
solid-description: Verifies premature stopping resumes the original production review child and isolated workflow.
"""


class TestProductionChildStopLive(unittest.TestCase):
    __test__ = False
    MODEL_PROFILE: str

    def test_premature_stop_resumes_original_run(self):
        with tempfile.TemporaryDirectory(prefix="solid-coder-stop-") as temporary:
            case = ProductionStopCaseFactory().make(self, _ROOT, Path(temporary))
            started = case.flow.flow_start(case.workflow, isolated=True)
            self.assertFalse(started.error)
            location = case.locator.locate(started.run_id)
            print(f"Stop run events: {location.events_path}", flush=True)
            runner = ProductionStopSessionFactory().make(started.run_id)
            execute = ProfiledLiveSessionFactory().make(
                _ROOT, runner, McpConfigProfile.GATE_FLOW
            )
            session = execute(
                self.MODEL_PROFILE,
                case.instruction.substitute(
                    run_id=started.run_id,
                    first_instance_id=started.steps[0].instance_id,
                ),
                LiveSessionArtifactScope(domain="stop", scenario="production-child"),
                Path(temporary),
                _ROOT,
                "mcp__solid-coder-flow-engine__flow_next",
            )
            case.assertions_for(started.run_id)(
                case.preserve(Path(location.events_path), session)
            )
            self.assertEqual(case.flow.flow_status(started.run_id).status, "done")
