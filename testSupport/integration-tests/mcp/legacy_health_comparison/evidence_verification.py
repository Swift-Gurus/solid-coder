"""Verifies and records the observed legacy comparison evidence."""

import json
import unittest
from collections.abc import Callable
from pathlib import Path

from harness.storage.content_hashing import ContentHashing
from legacy_health_comparison.execution_result import LegacyComparisonExecutionResult
from legacy_health_comparison.prepared_run import PreparedLegacyComparison
from legacy_health_comparison.settings import LegacyComparisonSettings

from testSupport.harness.codex.transcript.codex_health_review_submission import (
    CodexHealthReviewSubmission,
)
from testSupport.harness.codex.transcript.codex_token_usage import CodexTokenUsage
from testSupport.harness.review_comparison.review_comparison_run_evidence import (
    ReviewComparisonRunEvidence,
)
from testSupport.harness.review_comparison.review_comparison_stage_evidence import (
    ReviewComparisonStageEvidence,
)

"""
solid-name: LegacyComparisonEvidenceVerification
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Verifies and records legacy comparison evidence.
"""


class LegacyComparisonEvidenceVerification:
    def __init__(
        self,
        assertions: unittest.TestCase,
        verify_rule: Callable[[Path, object | None, str], None],
        submissions: Callable[[Path], list[CodexHealthReviewSubmission]],
        prompt: Callable[[Path], tuple[str, str]],
        usage: Callable[[Path], CodexTokenUsage],
        stage: Callable[..., ReviewComparisonStageEvidence],
        hasher: ContentHashing,
    ) -> None:
        self._assertions = assertions
        self._verify_rule = verify_rule
        self._submissions = submissions
        self._prompt = prompt
        self._usage = usage
        self._stage = stage
        self._hasher = hasher

    def verify(
        self,
        prepared: PreparedLegacyComparison,
        settings: LegacyComparisonSettings,
        result: LegacyComparisonExecutionResult,
    ) -> None:
        source_project = prepared.source_project
        artifact_directory = prepared.artifact_directory
        profile = prepared.profile
        health_root = prepared.health_root
        before = prepared.before
        violations = result.violations
        elapsed_seconds = result.elapsed_seconds
        after = set(health_root.glob("health-*"))
        new_health_directories = after - before
        self._assertions.assertEqual(len(new_health_directories), 1)
        preserved_health = artifact_directory / "health-output"
        (artifact_directory / "legacy-violations.json").write_text(
            json.dumps(
                [violation.model_dump(mode="json") for violation in violations or []],
                indent=2,
            ),
            encoding="utf-8",
        )
        self._verify_rule(
            preserved_health, settings.expected_rule, settings.expected_unit_name
        )

        submissions = self._submissions(
            artifact_directory / "codex-runtime" / "sessions"
        )
        self._assertions.assertTrue(submissions)
        self._assertions.assertTrue(submissions[-1].successful)
        active_rule_ids = sorted(
            principle.casefold() for principle in submissions[-1].principle_names
        )
        self._assertions.assertEqual(active_rule_ids, settings.rule_ids)
        transcript = submissions[-1].transcript_path
        instruction_prompt, instruction_hash = self._prompt(transcript)
        for marker in settings.prompt_markers:
            self._assertions.assertIn(marker, instruction_prompt)
        usage = self._usage(transcript)
        self._assertions.assertTrue(usage.available)
        review_stage = self._stage(
            transcript=transcript,
            prompt_marker="You are a SOLID code quality gate",
            completion_tool="submit_batch_findings",
        )
        evidence = ReviewComparisonRunEvidence(
            approach="legacy-health",
            phase="smoke",
            iteration=0,
            model_profile=settings.model_profile,
            model=profile.llm["model"],
            target_path=str(source_project.review_target),
            target_sha256=self._hasher.hash(source_project.review_target.read_bytes()),
            effective_instructions_sha256=instruction_hash,
            active_rule_ids=active_rule_ids,
            review_stage=review_stage,
            full_run=ReviewComparisonStageEvidence(
                elapsed_seconds=elapsed_seconds,
                token_usage=usage,
            ),
            reported_cost_available=False,
            reported_cost_usd=0,
            retry_count=max(0, len(submissions) - 1),
            error_count=sum(not submission.successful for submission in submissions),
            completed=True,
        )
        (artifact_directory / "comparison-evidence.json").write_text(
            evidence.model_dump_json(indent=2),
            encoding="utf-8",
        )
