"""Assembles legacy comparisons using the shared capture and transcript services."""

import os
import tempfile
import time
import unittest
from collections.abc import Callable
from functools import partial
from pathlib import Path

from findings.mcp_batch_submission_builder import McpBatchSubmissionBuilder
from findings.review_violation import ReviewViolation
from harness.storage.sha256_content_hasher import Sha256ContentHasher
from hooks.support.hook_utils import solid_coder_project_dir
from legacy_health_comparison.capture import LegacyComparisonCapture
from legacy_health_comparison.contract import LegacyComparisonContract
from legacy_health_comparison.environment import LegacyComparisonEnvironment
from legacy_health_comparison.evidence_verification import (
    LegacyComparisonEvidenceVerification,
)
from legacy_health_comparison.execution import LegacyComparisonExecution
from legacy_health_comparison.preparation import LegacyComparisonPreparation
from legacy_health_comparison.prompt_fingerprint_reader_factory import (
    LegacyPromptFingerprintReaderFactory,
)
from legacy_health_comparison.rule_output_assertions import LegacyRuleOutputAssertions
from legacy_health_comparison.settings import LegacyComparisonSettings
from pydantic import TypeAdapter

from testSupport.harness.codex.transcript.codex_transcript_token_usage_reader import (
    CodexTranscriptTokenUsageReader,
)
from testSupport.harness.codex_protocol.reader_factory import (
    CodexTranscriptReaderFactory,
)
from testSupport.harness.principle.harness_factory import (
    DirectHealthChecker,
    HookUtilsTomlLoader,
)
from testSupport.harness.profiles.model_profile_environment import (
    model_profile_environment,
)
from testSupport.harness.profiles.model_profile_loader import ModelProfileLoader
from testSupport.harness.review_comparison.review_comparison_source_project import (
    ReviewComparisonSourceProject,
)
from testSupport.harness.session.codex_live_session_runner_factory import (
    CodexLiveSessionRunnerFactory,
)
from testSupport.harness.session.live_session_artifact_directory_creator import (
    LiveSessionArtifactDirectoryCreator,
)
from testSupport.workflows.review.expectations.live_rule_validation_expectation import (
    LiveRuleValidationExpectation,
)

_ROOT = Path(__file__).resolve().parents[4]
"""
solid-name: LegacyHealthComparisonFactory
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Creates configured legacy review comparison capabilities.
"""


class LegacyHealthComparisonFactory:
    def __init__(self, plugin_root: Path = _ROOT) -> None:
        self._plugin_root = plugin_root

    def make(
        self, assertions: unittest.TestCase
    ) -> Callable[[LegacyComparisonSettings, str], None]:
        components = CodexLiveSessionRunnerFactory().make_components()
        environment = LegacyComparisonEnvironment(os.environ)
        capture = LegacyComparisonCapture(
            components.runtime.preserve, components.evidence.write, time.monotonic
        )
        preparation = LegacyComparisonPreparation(
            self._plugin_root,
            ReviewComparisonSourceProject.create,
            LiveSessionArtifactDirectoryCreator().create,
            ModelProfileLoader(self._plugin_root, HookUtilsTomlLoader()),
            solid_coder_project_dir,
            assertions.addCleanup,
        )
        execution = LegacyComparisonExecution(
            partial(DirectHealthChecker, plugin_root=self._plugin_root),
            components.authentication.link,
            environment.activate,
            environment.preserve,
            partial(
                tempfile.TemporaryDirectory,
                prefix="solid-coder-legacy-comparison-codex-home-",
            ),
            model_profile_environment,
            capture.capture,
            time.monotonic,
        )
        rule_assertions = LegacyRuleOutputAssertions(
            assertions,
            LiveRuleValidationExpectation.model_validate,
            McpBatchSubmissionBuilder().build,
            TypeAdapter(tuple[ReviewViolation, ...]).validate_python,
        )
        readers = CodexTranscriptReaderFactory()
        verification = LegacyComparisonEvidenceVerification(
            assertions,
            rule_assertions.verify,
            readers.make_health_reader().read,
            LegacyPromptFingerprintReaderFactory().make(),
            CodexTranscriptTokenUsageReader().read,
            readers.make_stage_reader().read,
            Sha256ContentHasher(),
        )
        return LegacyComparisonContract(
            preparation.prepare, execution.run, verification.verify
        ).run
