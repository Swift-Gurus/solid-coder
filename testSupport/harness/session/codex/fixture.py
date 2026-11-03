"""Assembles isolated lifecycle dependencies for offline session tests."""

import os
import shutil
import tempfile
import unittest
from functools import partial
from pathlib import Path
from unittest.mock import Mock

from testSupport.harness.codex.transcript.codex_transcript_token_usage_reader import (
    CodexTranscriptTokenUsageReader,
)
from testSupport.harness.session.codex.artifacts import CodexSessionArtifacts
from testSupport.harness.session.codex.captured_session_fixture import (
    CodexCapturedSessionFixture,
)
from testSupport.harness.session.codex.configuration import (
    CodexSessionConfigurationWriter,
)
from testSupport.harness.session.codex.evidence import CodexExecutionEvidenceWriter
from testSupport.harness.session.codex.process_event import CodexProcessEvent
from testSupport.harness.session.codex.result_reader import CodexSessionResultReader
from testSupport.harness.session.codex.runtime import CodexRuntimeArtifactPreserver
from testSupport.harness.session.codex.setup import CodexSessionSetup
from testSupport.harness.session.codex_live_session_runner import CodexLiveSessionRunner
from testSupport.harness.session.live_session_artifact_scope import (
    LiveSessionArtifactScope,
)
from testSupport.harness.session.live_session_request import LiveSessionRequest

"""
solid-name: CodexSessionFixture
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Assembles isolated lifecycle collaborators for offline session checks.
"""


class CodexSessionFixture(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.home = self.root / "home"
        self.home.mkdir()
        self.artifacts = self.root / "artifacts"
        self.artifacts.mkdir()
        self.configuration = CodexSessionConfigurationWriter("python")
        self.runtime = CodexRuntimeArtifactPreserver()
        self.create_artifacts = Mock(return_value=self.artifacts)
        self.execute = Mock()
        self.provision = Mock()
        self.configure = Mock()
        self.authenticate = Mock()
        self.clock = Mock(side_effect=[100.0, 112.5])
        self.preserve = Mock(wraps=self.runtime.preserve)
        setup = CodexSessionSetup(self.configure, self.authenticate, os.environ.copy)
        evidence = CodexExecutionEvidenceWriter(CodexTranscriptTokenUsageReader().read)
        artifacts = CodexSessionArtifacts(self.preserve, evidence.write, self.clock)
        reader = CodexSessionResultReader(CodexProcessEvent.model_validate_json)
        self.runner = CodexLiveSessionRunner(
            create_artifacts=self.create_artifacts,
            create_home=Mock(return_value=str(self.home)),
            prepare=setup.prepare,
            provision=self.provision,
            execute=self.execute,
            read_result=reader.read,
            capture=artifacts.capture,
            cleanup=partial(shutil.rmtree, ignore_errors=True),
            clock=self.clock,
        )
        self.request = LiveSessionRequest(
            prompt="prompt",
            artifact_scope=LiveSessionArtifactScope(domain="runner", scenario="codex"),
            project_root=Path("/project"),
            plugin_root=Path("/plugin"),
            model="model",
            timeout=10,
            allowed_tools="",
            mcp_config="",
        )
        self.output = CodexCapturedSessionFixture(
            self.runner,
            self.request,
            self.home,
            self.artifacts,
            self.execute,
            self.create_artifacts,
            self,
        )
