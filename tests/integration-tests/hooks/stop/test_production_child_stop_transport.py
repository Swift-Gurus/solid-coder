"""Verifies real Codex Stop continuation using scripted local responses only."""

import shutil
import sys
from dataclasses import replace
from importlib import import_module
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

_FIXTURES = _ROOT / "testSupport/integration-tests/hooks/stop/production_child/fixtures"
WorkflowHealthCheckerFixture = import_module(
    "testSupport.mcp-server.hooks.workflow_health_checker_fixture"
).WorkflowHealthCheckerFixture

"""
solid-name: TestProductionChildStopTransport
solid-category: unit-test
solid-description: Verifies production child Stop denial causes continuation of its original isolated run without external inference.
"""


class TestProductionChildStopTransport(WorkflowHealthCheckerFixture):
    __test__ = True

    def setUp(self):
        if shutil.which("codex") is None:
            self.skipTest(
                "Real Codex CLI unavailable; cannot validate local transport."
            )
        super().setUp()
        self.fixture = OfflineStopCaseFactory().make(self, _ROOT)

    def test_stop_denial_reaches_the_client_and_same_run_completes(self):
        fixture = self.fixture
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
        location = case.locator.locate(started.run_id)
        print(f"Stop run events: {location.events_path}", flush=True)

        session = self._run_script(started.run_id, request, "fixture-1")

        case.assertions_for(started.run_id)(
            case.preserve(Path(location.events_path), session)
        )
        self.assertEqual(case.flow.flow_status(started.run_id).status, "done")

    def test_first_stop_allows_when_flow_engine_disconnects(self):
        self._assert_first_stop_after_failure("transport")

    def test_first_stop_allows_after_escaped_flow_handler_failure(self):
        self._assert_first_stop_after_failure("handler")

    def _assert_first_stop_after_failure(self, failure):
        fixture = self.fixture
        case = fixture.case
        started = case.flow.flow_start(case.workflow, isolated=True)
        self.assertFalse(started.error)
        events = Path(case.locator.locate(started.run_id).events_path)
        before = events.read_bytes()
        server = _FIXTURES / "fixture-2" / "server.py"
        request = replace(
            fixture.request,
            mcp_config=JsonSerializer().serialize(
                {
                    "mcpServers": {
                        "solid-coder-flow-engine": {
                            "command": sys.executable,
                            "args": [str(server), failure],
                        },
                    }
                }
            ),
        )

        session = self._run_script(started.run_id, request, "fixture-2")

        self.assertIn(
            f"The workflow tool failed for run {started.run_id}", session.final_output
        )
        self.assertEqual(events.read_bytes(), before)
        self.flow.flow_start.return_value = started
        self.flow.flow_status.side_effect = case.flow.flow_status
        self.runner.run.return_value = session.final_output

        with self.assertRaises(RuntimeError) as raised:
            self.sut.check(
                content="struct NewFeature {}",
                path="/project/Sources/NewFeature.swift",
                language="Swift",
                parent_session_id="stop-test-parent",
            )

        diagnostic = str(raised.exception)
        self.assertIn(
            f"did not complete: in_progress (run_id={started.run_id})", diagnostic
        )
        self.assertIn(session.final_output, diagnostic)
        self.result_reader.read.assert_not_called()

    def _run_script(self, run_id, request, fixture_name):
        fixture = self.fixture
        responses = StopScript(
            (_FIXTURES / fixture_name / "responses.json").read_text(), JsonLoader()
        ).items(run_id)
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
                run_id,
                tuple(arguments),
                fixture.preparation.prepare,
            )
            return runner.run(request)
