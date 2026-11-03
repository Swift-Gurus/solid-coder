"""Assembles offline real-client transport probes from existing session support."""

import shutil
import subprocess
from pathlib import Path

import pytest
from codex_tool_output.command_builder import LoopbackCodexCommandBuilder
from codex_tool_output.evidence_reader import LoopbackTransportEvidenceReader
from codex_tool_output.fixtures.provider import scripted_provider
from codex_tool_output.preparation import LoopbackTransportPreparation
from codex_tool_output.session import LoopbackTransportSession
from harness.serialization.json_loading import JsonLoader
from harness.storage.sha256_content_hasher import Sha256ContentHasher
from health.codex.codex_command_builder import CodexCommandBuilder
from health.codex.codex_mcp_config_argument_builder_factory import (
    CodexMcpConfigArgumentBuilderFactory,
)
from serialization.json_serializer import JsonSerializer

from testSupport.harness.session.codex.execution import CodexSessionExecution
from testSupport.harness.session.codex.output_writer import CodexSessionOutputWriter
from testSupport.harness.session.codex.process import CodexSessionProcess
from testSupport.harness.session.codex_live_session_command_builder import (
    CodexLiveSessionCommandBuilder,
)
from testSupport.harness.session.live_session_artifact_directory_creator import (
    LiveSessionArtifactDirectoryCreator,
)
from testSupport.harness.session.live_session_artifact_scope import (
    LiveSessionArtifactScope,
)


@pytest.fixture
def codex_transport():
    if shutil.which("codex") is None:
        pytest.skip("Real Codex CLI unavailable; offline transport coverage cannot run")
    root = Path(__file__).resolve().parents[4]
    fixtures = Path(__file__).parent / "fixtures"
    serializer = JsonSerializer()
    policy = CodexMcpConfigArgumentBuilderFactory().make()

    def gate(request, result_path):
        return CodexCommandBuilder(
            request.model,
            request.mcp_config,
            policy,
            request.tool_output_token_limit,
            request.allowed_tools,
        ).build(result_path)

    builders = {"gate": gate, "shared": CodexLiveSessionCommandBuilder(policy).build}

    def command(launcher, request, result_path, url, wrapped, global_limit):
        return LoopbackCodexCommandBuilder(builders[launcher], serializer).build(
            request, result_path, url, wrapped, global_limit
        )

    def execute(argv, request, environment, result_path, artifacts):
        process = CodexSessionProcess(lambda request, result_path: argv, subprocess.run)
        CodexSessionExecution(
            process.invoke, CodexSessionOutputWriter().write, subprocess.TimeoutExpired
        ).execute(request, environment, result_path, artifacts)

    def artifacts(scenario):
        return LiveSessionArtifactDirectoryCreator().create(
            root,
            "codex",
            LiveSessionArtifactScope(domain="offline-transport", scenario=scenario),
        )

    def record_command(directory, argv):
        (directory / "command.json").write_text(serializer.serialize(argv, indent=2))

    return LoopbackTransportSession(
        artifacts,
        LoopbackTransportPreparation(root, fixtures, JsonLoader(), serializer).prepare,
        scripted_provider,
        command,
        execute,
        record_command,
        LoopbackTransportEvidenceReader(
            JsonLoader(), serializer, Sha256ContentHasher()
        ).read,
    ).run
