"""Constructs standalone Codex sessions with the production launch-policy adapter."""

import os
import shutil
import subprocess
import sys
import tempfile
import time
from collections.abc import Callable
from functools import partial
from pathlib import Path

from health.codex.codex_mcp_config_argument_builder_factory import (
    CodexMcpConfigArgumentBuilderFactory,
)

from testSupport.harness.codex.transcript.codex_transcript_token_usage_reader import (
    CodexTranscriptTokenUsageReader,
)
from testSupport.harness.session.codex.artifacts import CodexSessionArtifacts
from testSupport.harness.session.codex.authentication import CodexSessionAuthentication
from testSupport.harness.session.codex.components import CodexSessionComponents
from testSupport.harness.session.codex.components_creating import (
    CodexSessionComponentsCreating,
)
from testSupport.harness.session.codex.configuration import (
    CodexSessionConfigurationWriter,
)
from testSupport.harness.session.codex.evidence import CodexExecutionEvidenceWriter
from testSupport.harness.session.codex.execution import CodexSessionExecution
from testSupport.harness.session.codex.output_writer import CodexSessionOutputWriter
from testSupport.harness.session.codex.plugin_install_result import (
    CodexPluginInstallResult,
)
from testSupport.harness.session.codex.process import CodexSessionProcess
from testSupport.harness.session.codex.process_event import CodexProcessEvent
from testSupport.harness.session.codex.provisioner import CodexPluginProvisioner
from testSupport.harness.session.codex.result_reader import CodexSessionResultReader
from testSupport.harness.session.codex.runtime import CodexRuntimeArtifactPreserver
from testSupport.harness.session.codex.session_executing import CodexSessionExecuting
from testSupport.harness.session.codex.setup import CodexSessionSetup
from testSupport.harness.session.codex_live_session_command_builder import (
    CodexLiveSessionCommandBuilder,
)
from testSupport.harness.session.codex_live_session_runner import CodexLiveSessionRunner
from testSupport.harness.session.live_session_artifact_directory_creator import (
    LiveSessionArtifactDirectoryCreator,
)
from testSupport.harness.session.live_session_request import LiveSessionRequest

"""
solid-name: CodexSessionComponentsFactory
solid-category: unit-test
solid-description: Constructs isolated Codex session capabilities.
"""


class CodexSessionComponentsFactory(CodexSessionComponentsCreating):
    def make_components(
        self,
        *,
        execution: CodexSessionExecuting | None = None,
        prepare: Callable[[Path, LiveSessionRequest], dict[str, str]] | None = None,
        provision: Callable[[LiveSessionRequest, dict[str, str], Path], None]
        | None = None,
    ) -> CodexSessionComponents:
        commands = CodexLiveSessionCommandBuilder(
            CodexMcpConfigArgumentBuilderFactory().make()
        )
        configuration = CodexSessionConfigurationWriter(sys.executable)
        authentication = CodexSessionAuthentication(Path.home() / ".codex/auth.json")
        setup = CodexSessionSetup(
            configuration.write, authentication.link, os.environ.copy
        )
        provisioner = CodexPluginProvisioner(
            subprocess.run, CodexPluginInstallResult.model_validate_json
        )
        process = CodexSessionProcess(commands.build, subprocess.run)
        execution = execution or CodexSessionExecution(
            process.invoke, CodexSessionOutputWriter().write, subprocess.TimeoutExpired
        )
        result_reader = CodexSessionResultReader(CodexProcessEvent.model_validate_json)
        runtime = CodexRuntimeArtifactPreserver()
        evidence = CodexExecutionEvidenceWriter(CodexTranscriptTokenUsageReader().read)
        artifacts = CodexSessionArtifacts(
            runtime.preserve, evidence.write, time.monotonic
        )
        runner = CodexLiveSessionRunner(
            create_artifacts=LiveSessionArtifactDirectoryCreator().create,
            create_home=partial(tempfile.mkdtemp, prefix="solid-coder-codex-home-"),
            prepare=prepare or setup.prepare,
            provision=provision or provisioner.install,
            execute=execution.execute,
            read_result=result_reader.read,
            capture=artifacts.capture,
            cleanup=partial(shutil.rmtree, ignore_errors=True),
            clock=time.monotonic,
        )
        return CodexSessionComponents(
            runner,
            configuration,
            authentication,
            execution,
            provisioner,
            runtime,
            evidence,
        )
