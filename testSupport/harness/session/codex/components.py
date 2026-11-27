"""Exposes the assembled session capabilities to their owning consumers."""

from dataclasses import dataclass

from testSupport.harness.session.codex.authentication import CodexSessionAuthentication
from testSupport.harness.session.codex.configuration import (
    CodexSessionConfigurationWriter,
)
from testSupport.harness.session.codex.evidence import CodexExecutionEvidenceWriter
from testSupport.harness.session.codex.provisioner import CodexPluginProvisioner
from testSupport.harness.session.codex.runtime import CodexRuntimeArtifactPreserver
from testSupport.harness.session.codex.session_executing import CodexSessionExecuting
from testSupport.harness.session.codex_live_session_runner import CodexLiveSessionRunner

"""
solid-name: CodexSessionComponents
solid-category: model
solid-spec: [SPEC-077]
solid-description: Holds the constructed integration-session capabilities for their owning consumers.
"""


@dataclass(frozen=True)
class CodexSessionComponents:
    runner: CodexLiveSessionRunner
    configuration: CodexSessionConfigurationWriter
    authentication: CodexSessionAuthentication
    execution: CodexSessionExecuting
    provisioner: CodexPluginProvisioner
    runtime: CodexRuntimeArtifactPreserver
    evidence: CodexExecutionEvidenceWriter
