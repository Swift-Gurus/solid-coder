import json
from collections.abc import Callable
from pathlib import Path

from findings.mcp_batch_submission_builder import McpBatchSubmissionBuilder
from harness.review.review_result import ReviewResult
from harness.rule.rule_review_result import RuleReviewResult
from source.analysis.provenance.resolved_type_inspections import ResolvedTypeInspections

from testSupport.harness.codex.transcript.codex_health_review_submission import (
    CodexHealthReviewSubmission,
)
from testSupport.harness.live_review.assertions.assertions import LiveReviewAssertions
from testSupport.harness.live_review.assertions.evidence_reader import (
    LiveReviewEvidenceReader,
)

"""
solid-name: LiveGateResultVerification
solid-category: unit-test
solid-spec: [SPEC-039]
solid-description: Verifies persisted live gate findings.
"""


class LiveGateResultVerification:
    def __init__(
        self,
        case,
        read_submissions: Callable[[Path], list[CodexHealthReviewSubmission]],
    ) -> None:
        self._case = case
        self._read_submissions = read_submissions

    def verify(self, run_directory: Path, denial: str) -> None:
        case = self._case
        review_directory = run_directory / "results" / "review"
        result = ReviewResult.model_validate_json(
            (review_directory / "result.json").read_text()
        )
        case.assertions.assertEqual(result.workflow_id, "solid-gate-on-write")
        case.assertions.assertEqual(
            result.severity,
            "SEVERE" if case.EXPECTED_DECISION == "deny" else "COMPLIANT",
        )
        case.assertions.assertEqual(
            {rule.workflow_id for rule in result.rule_results},
            {"code-smells", "frontmatter", "srp", "ocp", "lsp", "isp", "dry"},
        )
        case.assertions.assertEqual(
            len({rule.rule_instance_id for rule in result.rule_results}),
            len(result.rule_results),
        )
        for rule in result.rule_results:
            persisted = (
                review_directory
                / rule.workflow_id
                / rule.rule_instance_id
                / "result.json"
            )
            case.assertions.assertEqual(
                RuleReviewResult.model_validate_json(persisted.read_text()), rule
            )
            case.assertions.assertEqual(rule.scoring_authority, "mcp")
        case.assertions.assertTrue(result.rule_results)
        if case.EXPECTED_DECISION == "allow":
            case.assertions.assertTrue(
                all(rule.severity == "COMPLIANT" for rule in result.rule_results)
            )
        document = LiveReviewEvidenceReader().read(run_directory, case.content)
        document["denial"] = denial
        document["rules"] = {}
        document["metrics"] = {}
        for rule in result.rule_results:
            document["rules"].setdefault(rule.workflow_id, {})[
                str(rule.provenance.source_index)
            ] = rule.model_dump(mode="json")
            for metric in rule.metrics:
                identity = f"{rule.workflow_id}:{rule.provenance.source_index}:{metric.metric_id}:{metric.observation_id}"
                document["metrics"][identity] = metric.model_dump(mode="json")
        inspections = [
            inspection
            for event in document["events"]
            if event["local_step_id"] == "prepare_type_inspections"
            for inspection in ResolvedTypeInspections.model_validate(
                event["outputs"]
            ).inspections
        ]
        document["inspections"] = {}
        document["inspection_bindings"] = {}
        for inspection in inspections:
            operand = inspection.inspection.operand
            document["inspections"].setdefault(operand, []).append(
                inspection.model_dump(mode="json")
            )
            if inspection.verified:
                document["inspection_bindings"].setdefault(operand, []).append(
                    [
                        role.resolution.model_dump_json(
                            include={"kind", "symbol_id", "identity"}
                        )
                        for role in (inspection.value, inspection.contract)
                    ]
                )
        assertions = LiveReviewAssertions(case.assertions)
        for expected in case._expectations:
            assertions.verify_checks(document, expected.checks)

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
            McpBatchSubmissionBuilder().build(
                {path.parent.name: json.loads(path.read_text())}
            )
            for path in outputs
        ]
        case.assertions.assertEqual(
            {
                principle.label.casefold()
                for batch in batches
                for principle in batch.principles
            },
            {"code-smells", "frontmatter", "srp", "ocp", "lsp", "isp", "dry"},
        )
        violations = [
            violation
            for batch in batches
            for principle in batch.principles
            for file in principle.output.files
            for unit in file.units
            for violation in unit.violations
        ]
        case.assertions.assertEqual(
            any(item.severity == "SEVERE" for item in violations),
            case.EXPECTED_DECISION == "deny",
        )
        if case.llm.backend == "codex":
            evidence = self._read_submissions(case.artifacts / "codex-runtime/sessions")
            case.assertions.assertTrue(evidence)
            case.assertions.assertTrue(all(item.successful for item in evidence))
