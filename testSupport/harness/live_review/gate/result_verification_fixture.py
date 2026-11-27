"""Builds persisted review evidence for offline gate identity regressions."""

from types import SimpleNamespace
from unittest import TestCase

import pytest
from findings.metric_additional_info import MetricAdditionalInfo
from harness.metric.rule_metric_decision import RuleMetricDecision
from harness.review.review_result import ReviewResult
from harness.rule.rule_exception_decision import RuleExceptionDecision
from harness.rule.rule_review_provenance import RuleReviewProvenance
from harness.rule.rule_review_result import RuleReviewResult
from source.analysis.provenance.resolved_type_inspections import ResolvedTypeInspections

from testSupport.harness.codex_protocol.reader_factory import (
    CodexTranscriptReaderFactory,
)
from testSupport.harness.evidence.live_gate_event import LiveGateEvent
from testSupport.harness.live_review.assertions.check import LiveReviewCheck
from testSupport.harness.live_review.assertions.expectation import LiveReviewExpectation
from testSupport.harness.live_review.gate.live_gate_findings_verification_factory import (
    LiveGateFindingsVerificationFactory,
)
from testSupport.harness.live_review.gate.live_gate_rule_coverage_verification import (
    LiveGateRuleCoverageVerification,
)

"""
solid-name: gate_result
solid-category: unit-test
solid-spec: [SPEC-075]
solid-description: Persists typed completed review evidence and fixture-owned uniqueness checks for gate identity verification.
"""


@pytest.fixture
def gate_result(tmp_path):
    def persist(inspections):
        directory = tmp_path / "run"
        review_directory = directory / "results/review"
        review_directory.mkdir(parents=True)
        info = MetricAdditionalInfo(
            reasoning="Recorded review", evidence="Recorded source"
        )
        rules = [
            RuleReviewResult(
                workflow_id=name,
                rule_instance_id=name,
                provenance=RuleReviewProvenance(
                    kind="root", scope_identity=name, source_index=0
                ),
                severity="COMPLIANT",
                exception=RuleExceptionDecision(
                    is_exception=False, additional_info=info
                ),
                metrics=[
                    RuleMetricDecision(
                        metric_id="fixture",
                        value=0,
                        severity="COMPLIANT",
                        additional_info=info,
                    )
                ],
            )
            for name in (
                "code-smells",
                "frontmatter",
                "srp",
                "ocp",
                "lsp",
                "isp",
                "dry",
            )
        ]
        result = ReviewResult(
            workflow_id="solid-gate-on-write", severity="COMPLIANT", rule_results=rules
        )
        (review_directory / "result.json").write_text(result.model_dump_json())
        for rule in rules:
            path = review_directory / rule.workflow_id / rule.rule_instance_id
            path.mkdir(parents=True)
            (path / "result.json").write_text(rule.model_dump_json())
        event = LiveGateEvent(
            event="step_completed",
            local_step_id="prepare_type_inspections",
            outputs=ResolvedTypeInspections(inspections=inspections).model_dump(
                mode="json"
            ),
        )
        (directory / "events.jsonl").write_text(
            event.model_dump_json() + '\n{"event":"run_completed"}\n'
        )
        (directory / "workflow.yaml").write_text("{}")
        case = SimpleNamespace(
            assertions=TestCase(),
            EXPECTED_DECISION="allow",
            content="Recorded source",
            _expectations=[
                LiveReviewExpectation(
                    checks=[
                        LiveReviewCheck(
                            path="inspection_bindings/store/0", op="unique"
                        ),
                    ]
                )
            ],
        )
        return LiveGateFindingsVerificationFactory().make(
            case,
            CodexTranscriptReaderFactory().make_health_reader().read,
            LiveGateRuleCoverageVerification(case.assertions),
        ), directory

    return persist
