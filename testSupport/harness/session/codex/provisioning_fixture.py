"""Stages an isolated plugin installation for provisioning checks."""

import json
import tempfile
import unittest
from pathlib import Path
from subprocess import CompletedProcess
from unittest.mock import patch

from testSupport.harness.session.codex_live_session_runner_factory import (
    CodexLiveSessionRunnerFactory,
)
from testSupport.harness.session.live_session_artifact_scope import (
    LiveSessionArtifactScope,
)
from testSupport.harness.session.live_session_request import LiveSessionRequest

"""
solid-name: CodexProvisioningFixture
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Stages isolated checkout and installed plugin configurations for provisioning checks.
"""


class CodexProvisioningFixture(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.home = self.root / "home"
        checkout = self.root / "checkout"
        self.source = checkout / ".config/mise/config.toml"
        self.source.parent.mkdir(parents=True)
        self.source.write_text('[tools]\npython = "3.12.15"\n')
        self.installed = self.home / "plugins/cache/solid-coder/solid-coder/1.7.18"
        self.config = self.installed / ".config/mise/config.toml"
        self.config.parent.mkdir(parents=True)
        self.config.write_bytes(self.source.read_bytes())
        self.environment = {"CODEX_HOME": str(self.home)}
        self.request = LiveSessionRequest(
            prompt="prompt",
            artifact_scope=LiveSessionArtifactScope(domain="runner", scenario="codex"),
            project_root=self.root,
            plugin_root=checkout,
            model="model",
            timeout=10,
            allowed_tools="",
            mcp_config="",
        )
        self.install = CompletedProcess(
            [], 0, json.dumps({"installedPath": str(self.installed)}), ""
        )
        self.trust = CompletedProcess([], 0, "trusted exact config", "")
        process_patch = patch(
            "testSupport.harness.session.codex_live_session_runner_factory.subprocess.run",
            side_effect=[self.install, self.trust],
        )
        self.process = process_patch.start()
        self.addCleanup(process_patch.stop)
        self.provisioner = CodexLiveSessionRunnerFactory().make_components().provisioner
