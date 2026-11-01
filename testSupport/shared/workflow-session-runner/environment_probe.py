"""Captures the child environment at the Codex workflow process boundary."""

from pathlib import Path
from unittest.mock import patch

from testSupport.harness.session.codex_live_session_runner import CodexLiveSessionRunner
from testSupport.harness.session.live_session_artifact_scope import (
    LiveSessionArtifactScope,
)
from testSupport.harness.session.live_session_request import LiveSessionRequest


def capture_workflow_environment(root: Path) -> dict[str, str]:
    artifact = root / "artifacts"
    artifact.mkdir(parents=True)
    (artifact / "last-message.txt").write_text("completed")
    request = LiveSessionRequest(
        prompt="Run the workflow.",
        artifact_scope=LiveSessionArtifactScope(domain="runner", scenario="session"),
        project_root=root,
        plugin_root=root,
        model="unused",
        timeout=10,
        allowed_tools="flow_start,flow_next",
        mcp_config="unused",
    )
    runner = CodexLiveSessionRunner()
    with (
        patch(
            "testSupport.harness.session.codex_live_session_runner.LiveSessionArtifactDirectoryCreator.create",
            return_value=artifact,
        ),
        patch.object(runner, "_write_config"),
        patch.object(runner, "_link_auth"),
        patch.object(runner, "_install_plugin"),
        patch.object(runner, "_preserve_runtime"),
        patch.object(runner, "_write_execution_evidence"),
        patch.object(
            runner,
            "_execute",
            return_value='{"type":"thread.started","thread_id":"workflow-child"}\n',
        ) as execute,
    ):
        runner.run(request)
    return execute.call_args.args[1]
