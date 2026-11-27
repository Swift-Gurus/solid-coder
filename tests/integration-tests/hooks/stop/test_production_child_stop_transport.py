"""Verifies real Codex Stop continuation using scripted local responses only."""

import shutil
import sys
import unittest
from dataclasses import replace
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(_ROOT / "testSupport/integration-tests/hooks/stop"))

from codex_tool_output.command_builder import LoopbackCodexCommandBuilder
from codex_tool_output.fixtures.provider import scripted_provider
from harness.serialization.json_loading import JsonLoader
from production_child.offline_case_factory import OfflineStopCaseFactory
from production_child.session_factory import ProductionStopSessionFactory
from production_child.stop_script import StopScript
from serialization.json_serializer import JsonSerializer

"""
solid-name: TestProductionChildStopTransport
solid-category: unit-test
solid-description: Verifies production child Stop denial causes continuation of its original isolated run without external inference.
"""


class TestProductionChildStopTransport(unittest.TestCase):
    def test_stop_denial_reaches_the_client_and_same_run_completes(self):
        if shutil.which("codex") is None:
            self.skipTest(
                "Real Codex CLI unavailable; cannot validate local transport."
            )
        fixture = OfflineStopCaseFactory().make(self, _ROOT)
        case = fixture.case
        started = case.flow.flow_start(case.workflow, isolated=True)
        self.assertFalse(started.error)
        request = replace(
            fixture.request,
            prompt=case.instruction.substitute(
                run_id=started.run_id,
                first_instance_id=started.steps[0].instance_id,
            ),
        )
        responses = StopScript(
            (
                _ROOT
                / "testSupport/integration-tests/hooks/stop/production_child/fixtures/fixture-1/responses.json"
            ).read_text(),
            JsonLoader(),
        ).items(started.run_id)
        location = case.locator.locate(started.run_id)
        print(f"Stop run events: {location.events_path}", flush=True)

        with scripted_provider(
            fixture.provider_artifacts, False, responses=responses
        ) as provider:
            arguments = LoopbackCodexCommandBuilder(
                lambda request, path: [], JsonSerializer()
            ).build(
                request,
                fixture.provider_artifacts / "unused-result.txt",
                provider,
                False,
                None,
                hooks_enabled=True,
            )
            runner = ProductionStopSessionFactory().make(
                started.run_id,
                tuple(arguments),
                fixture.preparation.prepare,
            )
            session = runner.run(request)

        case.assertions_for(started.run_id)(
            case.preserve(Path(location.events_path), session)
        )
        self.assertEqual(case.flow.flow_status(started.run_id).status, "done")
