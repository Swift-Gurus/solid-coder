"""Runs both worker modes and nested ownership in the configured native host."""

import json
import shutil
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextvars import copy_context
from pathlib import Path

import pytest
from harness.run.event_replayer import EventParser
from parallel_delegation.configured_delegation_audit import ConfiguredDelegationAudit
from parallel_delegation.configured_delegation_codex_execution import (
    ConfiguredDelegationCodexExecution,
)
from parallel_delegation.configured_delegation_project_factory import (
    ConfiguredDelegationProjectFactory,
)
from parallel_delegation.configured_delegation_project_settings import (
    ConfiguredDelegationProjectSettings,
)
from parallel_delegation.configured_delegation_run_events import (
    ConfiguredDelegationRunEvents,
)
from parallel_delegation.configured_delegation_stop_observer import (
    ConfiguredDelegationStopObserver,
)
from parallel_delegation.configured_delegation_trace_audit import (
    ConfiguredDelegationTraceAudit,
)
from parallel_delegation.configured_delegation_trace_calls import (
    ConfiguredDelegationTraceCalls,
)
from parallel_delegation.configured_delegation_trace_matcher import (
    ConfiguredDelegationTraceMatcher,
)
from parallel_delegation.configured_delegation_trace_metadata import (
    ConfiguredDelegationTraceMetadata,
)
from parallel_delegation.configured_delegation_trace_output import (
    ConfiguredDelegationTraceOutput,
)
from parallel_delegation.configured_delegation_trace_reader import (
    ConfiguredDelegationTraceReader,
)
from parallel_delegation.configured_delegation_transcript_loader import (
    ConfiguredDelegationTranscriptLoader,
)

from testSupport.harness.principle.harness_factory import HookUtilsTomlLoader
from testSupport.harness.profiles.model_profile_loader import ModelProfileLoader
from testSupport.harness.session.codex_live_session_runner_factory import (
    CodexLiveSessionRunnerFactory,
)
from testSupport.harness.session.live_session_artifact_directory_creator import (
    LiveSessionArtifactDirectoryCreator,
)
from testSupport.harness.session.live_session_artifact_scope import (
    LiveSessionArtifactScope,
)
from testSupport.harness.session.live_session_request import LiveSessionRequest
from testSupport.harness.workflow.event_reader import FlowRunEventReader

_ROOT = Path(__file__).resolve().parents[4]
pytestmark = [pytest.mark.live, pytest.mark.live_protocol_debug]

"""
solid-name: TestConfiguredDelegationLive
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Verifies overlapping session, subagent, and nested workflow lifecycles in a configured acceptance run.
"""


class TestConfiguredDelegationLive(unittest.TestCase):
    __test__ = False
    MODEL_PROFILE: str

    def test_configured_host_contract(self, *, mode: str) -> None:
        profile = ModelProfileLoader(_ROOT, HookUtilsTomlLoader()).load(
            self.MODEL_PROFILE
        )
        scope = LiveSessionArtifactScope("parallel-workflow-delegation", mode)
        saved = LiveSessionArtifactDirectoryCreator().create(
            _ROOT, profile.llm["backend"], scope
        )
        print(f"Configured {mode} workflow artifacts: {saved}", flush=True)
        with tempfile.TemporaryDirectory(
            prefix="solid-coder-native-delegation-"
        ) as directory:
            project = ConfiguredDelegationProjectFactory(
                ConfiguredDelegationProjectSettings().write
            ).make(Path(directory), profile, mode)
            started = project.preparation.call(
                "flow_start", {"flow": "delegation-parent", "isolated": True}
            )
            run_id = started["run_id"]
            owner = project.runs / "subagents" / run_id
            driver = (
                CodexLiveSessionRunnerFactory()
                .make_components(
                    execution=ConfiguredDelegationCodexExecution(
                        run_id, project.environment
                    ),
                    provision=lambda *_arguments: None,
                )
                .runner
            )
            request = LiveSessionRequest(
                "Drive the isolated workflow below through flow_next until it is terminal. "
                "Use only the workflow MCP and native agent tools. When delegations are offered, "
                "start separate native agents concurrently before continuing your own work. Each "
                "worker drives its own run_id. Wait for native completion before collecting a parallel "
                "group. For an automatic session group, let a single flow_next remain pending. "
                "Every synthetic step asks you to return ready=true. "
                f"Initial response: {json.dumps(started)}",
                scope,
                project.project,
                _ROOT,
                profile.llm["model"],
                min(profile.llm["timeout"], 25 if mode == "probe" else 150),
                "",
                "",
            )
            try:
                if mode == "nested":
                    with ThreadPoolExecutor(max_workers=1) as workers:
                        execution = workers.submit(
                            copy_context().run, driver.run, request
                        )
                        stops = ConfiguredDelegationStopObserver(
                            project.project, _ROOT, project.environment
                        ).observe(owner, execution.done)
                        session = execution.result()
                    self.assertIsNotNone(
                        stops, "No active nested Stop window was observed"
                    )
                    (saved / "active-stop.json").write_text(
                        json.dumps(stops, indent=2) + "\n"
                    )
                    self.assertEqual(stops["parent"]["decision"], "block")
                    self.assertEqual(stops["coordinator"]["decision"], "block")
                else:
                    session = driver.run(request)
                (saved / "session-artifacts.txt").write_text(
                    str(session.artifact_directory) + "\n"
                )
                read_events = FlowRunEventReader(EventParser()).read
                if mode == "probe":
                    self.assertEqual(
                        read_events(owner / "events.jsonl")[-1]["event"],
                        "run_completed",
                    )
                else:
                    run_events = ConfiguredDelegationRunEvents(read_events)
                    ConfiguredDelegationAudit(read_events, run_events).verify(
                        owner, mode
                    )
                    calls = ConfiguredDelegationTraceCalls()
                    decode = ConfiguredDelegationTraceOutput().decoded
                    correlation = ConfiguredDelegationTraceAudit(
                        run_events,
                        ConfiguredDelegationTraceReader(
                            ConfiguredDelegationTraceMatcher(calls.calls, decode),
                            ConfiguredDelegationTraceMetadata().metadata,
                        ),
                        calls,
                        decode,
                        ConfiguredDelegationTranscriptLoader().read,
                    ).verify(owner, mode, session.artifact_directory)
                    (saved / "host-correlation.json").write_text(
                        json.dumps(correlation, indent=2) + "\n"
                    )
            finally:
                shutil.copytree(owner, saved / "flow-run")
