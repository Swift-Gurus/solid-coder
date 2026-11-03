"""Verifies workflow sessions use the flow gate rather than legacy submission gating."""

import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[4]
for directory in [
    ROOT / "mcp-server/hooks",
    Path(__file__).resolve().parents[4] / "testSupport/harness",
    ROOT / "mcp-server",
]:
    sys.path.insert(0, str(directory))

from flow_transition_gate_factory import FlowTransitionGateFactory
from flow_transition_handler import FlowStopEvaluator, FlowTransitionHandler
from harness.run.flow_run_orchestrator_factory import FlowRunOrchestratorFactory
from harness.run.runs_base_dir_resolver import RunsBaseDirResolver
from harness.session.static_session_id_reader import StaticSessionIdReader
from hooks.handling.concurrent_handler_executor import ConcurrentHandlerExecutor
from hooks.handling.parallel_hook_dispatcher import ParallelHookDispatcher
from session.session_registry import register_session
from session_validation_handler import SessionValidationHandler

from testSupport.harness.session.codex.workflow_environment_fixture import (
    capture_workflow_environment,  # noqa: F401 — registers the shared pytest fixture.
)


@pytest.mark.parametrize("complete", [False, True])
def test_workflow_launch_routes_stop_to_existing_flow_gate(
    tmp_path, monkeypatch, complete, workflow_child_environment
):
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    monkeypatch.setenv("SOLID_CODER_SESSION_TYPE", "health_check")
    environment = workflow_child_environment()
    session_id = "workflow-child"
    register_session(session_id, environment["SOLID_CODER_SESSION_TYPE"], str(tmp_path))
    runs = RunsBaseDirResolver(project_dir_fn=lambda: tmp_path)
    flow = FlowRunOrchestratorFactory(
        base_dir_resolver=runs,
        plugin_root=ROOT,
        session_reader=StaticSessionIdReader(session_id),
    ).build()
    current = flow.flow_start(
        str(ROOT / "testSupport/mcp-server/hooks/stop/workflow-session/fixture-1.yaml")
    )
    if complete:
        while current.steps:
            current = flow.flow_next({step.instance_id: {} for step in current.steps})
        assert current.status == "done"
    dispatcher = ParallelHookDispatcher(
        ConcurrentHandlerExecutor(
            [
                SessionValidationHandler(),
                FlowTransitionHandler(
                    FlowStopEvaluator(
                        FlowTransitionGateFactory(
                            base_dir_resolver=runs,
                            session_id=session_id,
                        ).build()
                    )
                ),
            ]
        )
    )
    decision = dispatcher.dispatch({"session_id": session_id, "cwd": str(tmp_path)})
    if complete:
        assert decision.allow, decision.reason
    else:
        assert not decision.allow
        assert "Call flow_next" in decision.reason
    assert "submit_batch_findings" not in (decision.reason or "")
    assert os.environ["SOLID_CODER_SESSION_TYPE"] == "health_check"


def test_legacy_session_still_requires_findings_submission(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    register_session("legacy-child", "health_check", str(tmp_path))
    decision = SessionValidationHandler().handle(
        {"session_id": "legacy-child", "cwd": str(tmp_path)}
    )
    assert not decision.allow
    assert "submit_batch_findings" in decision.reason
