import json
from collections.abc import Callable
from pathlib import Path

from findings.batch_submission_building import BatchSubmissionBuilding
from violation_extractor import ViolationExtracting

from testSupport.harness.codex.transcript.codex_health_review_submission import (
    CodexHealthReviewSubmission,
)
from testSupport.harness.live_review.assertions.expectation import FULL_HEALTH_RULES
from testSupport.harness.live_review.gate.live_gate_findings_verifying import (
    LiveGateLegacyFindingsVerifying,
)
from testSupport.harness.live_review.gate.live_gate_fixture_contracts import (
    LiveGateRuleCoverageVerifying,
)

"""
solid-name: LiveGateLegacyFindingsVerification
solid-category: unit-test
solid-spec: [SPEC-039]
solid-description: Verifies legacy findings cover the requested source, declared units and required rule families.
"""


class LiveGateLegacyFindingsVerification(LiveGateLegacyFindingsVerifying):
    def __init__(
        self,
        case,
        read_submissions: Callable[[Path], list[CodexHealthReviewSubmission]],
        batches: BatchSubmissionBuilding,
        coverage: LiveGateRuleCoverageVerifying,
        scored: ViolationExtracting,
    ) -> None:
        self._case = case
        self._read_submissions = read_submissions
        self._batches = batches
        self._coverage = coverage
        self._scored = scored

    def verify_legacy(self) -> None:
        case = self._case
        case.assertions.assertFalse(
            list((case.audit / "runs/subagents").glob("*/events.jsonl"))
        )
        outputs = list(case.audit.rglob("review-output.json"))
        case.assertions.assertTrue(
            outputs, "The legacy hook returned without persisted findings"
        )
        batches = [
            self._batches.build({path.parent.name: json.loads(path.read_text())})
            for path in outputs
        ]
        observed = {
            principle.label.casefold()
            for batch in batches
            for principle in batch.principles
        }
        self._coverage.verify(observed, set(FULL_HEALTH_RULES))
        files = [
            file
            for batch in batches
            for principle in batch.principles
            for file in principle.output.files
        ]
        case.assertions.assertEqual(
            {Path(file.file_path).resolve() for file in files},
            {case.project.review_target.resolve()},
        )
        if case.EXPECTED_UNIT_NAMES:
            case.assertions.assertEqual(
                {unit.name for file in files for unit in file.units},
                set(case.EXPECTED_UNIT_NAMES),
            )
        violations = [
            violation
            for directory in {path.parent.parent for path in outputs}
            for violation in self._scored.extract(str(directory))
        ]
        case.assertions.assertEqual(
            bool(violations),
            case.EXPECTED_DECISION == "deny",
        )
        if case.llm.backend == "codex":
            evidence = self._read_submissions(case.artifacts / "codex-runtime/sessions")
            case.assertions.assertTrue(evidence)
            case.assertions.assertTrue(all(item.successful for item in evidence))
