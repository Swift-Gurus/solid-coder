"""Shares persisted scoring and execution checks across live review invocations."""

from pathlib import Path

from harness.review.review_result import ReviewResult
from harness.review.review_result_builder import ReviewResultBuilder
from harness.review.worst_review_severity_selector import WorstReviewSeveritySelector
from harness.rule.rule_review_result import RuleReviewResult
from harness.workflow.workflow_execution_mode import WorkflowExecutionMode
from harness.workflow.workflow_presentation_mode import WorkflowPresentationMode

from testSupport.harness.live_review.assertions.check import LiveReviewCheck
from testSupport.harness.live_review.assertions.check_assertions import (
    LiveReviewCheckAssertions,
)
from testSupport.harness.live_review.assertions.evidence_reader import (
    LiveReviewEvidenceReader,
)
from testSupport.harness.live_review.assertions.expectation import LiveReviewExpectation
from testSupport.harness.live_review.assertions.grounding_assertions import (
    LiveReviewGroundingAssertions,
)
from testSupport.harness.live_review.assertions.location_matcher import (
    LiveReviewLocationMatcher,
)
from testSupport.harness.live_review.assertions.metric_info_assertions import (
    LiveReviewMetricInfoAssertions,
)
from testSupport.harness.live_review.assertions.path import LiveReviewPath
from testSupport.harness.live_review.assertions.record_assertions import (
    LiveReviewRecordAssertions,
)
from testSupport.harness.live_review.assertions.record_matcher import (
    LiveReviewRecordMatcher,
)
from testSupport.harness.live_review.assertions.value_assertions import (
    LiveReviewValueAssertions,
)
from testSupport.harness.live_review.assertions.value_selector import (
    LiveReviewValueSelector,
)

"""
solid-name: LiveReviewAssertions
solid-category: unit-test
solid-spec: [SPEC-039]
solid-description: Verifies saved execution, scored findings and fixture-owned classification expectations for live reviews.
"""


class LiveReviewAssertions:
    def __init__(self, case) -> None:
        self._case = case
        self._reader = LiveReviewEvidenceReader()
        query = lambda document, path: LiveReviewPath(path).values(document)
        values = LiveReviewValueSelector(query)
        value_assertions = LiveReviewValueAssertions(case, query)
        matcher = LiveReviewRecordMatcher(LiveReviewLocationMatcher().matches)
        assertions = {
            name: value_assertions
            for name in (
                "equals",
                "count",
                "absent",
                "nonempty",
                "contains",
                "excludes",
                "same_as",
                "before",
                "unique",
            )
        }
        assertions.update(
            records=LiveReviewRecordAssertions(case, matcher.matches),
            metric_info=LiveReviewMetricInfoAssertions(case, query),
            grounded=LiveReviewGroundingAssertions(case, query),
        )
        self._checks = LiveReviewCheckAssertions(values.select, assertions)

    def verify(
        self, directory: Path, expectation: LiveReviewExpectation, source: str
    ) -> None:
        expected = expectation.rule
        document = self._reader.read(
            directory,
            source,
            expected.workflow_id if expected else None,
            expected.source_index if expected else 0,
        )
        events = document["audit"]
        self._case.assertEqual(
            WorkflowExecutionMode(document["workflow"]["execution"]),
            WorkflowExecutionMode.AGGREGATE,
        )
        self._case.assertEqual(
            WorkflowPresentationMode(document["workflow"]["presentation"]),
            WorkflowPresentationMode.COMBINED,
        )
        self._case.assertEqual(events[-1]["event"], "run_completed")
        self._case.assertFalse(
            {event.get("event") for event in events}
            & {"step_attempt_failed", "step_rejected", "run_failed"}
        )
        review = ReviewResult.model_validate(document["review"])
        self._case.assertEqual(
            review,
            ReviewResultBuilder(WorstReviewSeveritySelector()).build(
                review.workflow_id, review.rule_results
            ),
        )
        for rule in review.rule_results:
            path = (
                directory
                / "results/review"
                / rule.workflow_id
                / rule.rule_instance_id
                / "result.json"
            )
            self._case.assertEqual(
                RuleReviewResult.model_validate_json(path.read_text()), rule
            )
            self._case.assertEqual(rule.scoring_authority, "mcp")
        if expected is not None:
            self._verify_rule(document, expectation)
        self.verify_checks(document, expectation.checks)

    def verify_checks(self, document: dict, checks: list[LiveReviewCheck]) -> None:
        for check in checks:
            with self._case.subTest(path=check.path, operation=check.op):
                self._checks.verify(document, check)

    def _verify_rule(self, document: dict, expectation: LiveReviewExpectation) -> None:
        expected = expectation.rule
        rule = RuleReviewResult.model_validate(document["rule"])
        if not expectation.partial_metrics:
            related = [
                item
                for item in document["review"]["rule_results"]
                if item["workflow_id"] == expected.workflow_id
            ]
            self._case.assertEqual(len(related), expected.rule_result_count)
            if len(related) == len(document["review"]["rule_results"]):
                self._case.assertEqual(
                    document["review"]["severity"], expected.final_severity
                )
            self._case.assertEqual(rule.severity, expected.final_severity)
        self._case.assertEqual(rule.exception.is_exception, expected.is_exception)
        self._case.assertTrue(rule.exception.additional_info.reasoning)
        self._case.assertTrue(rule.exception.additional_info.evidence)
        identities = {
            (metric.metric_id, metric.observation_id) for metric in expected.metrics
        }
        actual = [
            metric
            for metric in rule.metrics
            if not expectation.partial_metrics
            or (metric.metric_id, metric.observation_id) in identities
        ]
        self._case.assertEqual(
            [
                (metric.metric_id, metric.observation_id, metric.value, metric.severity)
                for metric in actual
            ],
            [
                (metric.metric_id, metric.observation_id, metric.value, metric.severity)
                for metric in expected.metrics
            ],
        )
        required = {
            *expected.analysis_step_ids,
            *(metric.step_id for metric in expected.metrics),
            *expectation.exception_steps,
        }
        if expected.allow_auxiliary_steps:
            self._case.assertLessEqual(required, set(document["steps"]))
        else:
            self._case.assertEqual(required, set(document["steps"]))
        for metric in expected.metrics:
            events = document["steps"][metric.step_id]
            self._case.assertEqual(len(events), 1)
            self._case.assertEqual(events[0]["outputs"]["value"], metric.value)
            self._case.assertTrue(events[0]["outputs"]["additional_info"]["reasoning"])
            self._case.assertTrue(events[0]["outputs"]["additional_info"]["evidence"])
        for step in expectation.exception_steps:
            self._case.assertEqual(
                document["steps"][step][0]["outputs"]["is_exception"],
                expected.is_exception,
            )
        recorded = [
            event
            for event in document["audit"]
            if event.get("event") == "session_step_recorded"
            and str(event.get("instance_id", "")).startswith(
                rule.rule_instance_id + "."
            )
        ]
        recorded_ids = {
            step
            for step in required
            for event in recorded
            if event["instance_id"].endswith(f".{step}-1")
        }
        self._case.assertEqual(recorded_ids, required)
        if not expected.allow_auxiliary_steps:
            self._case.assertEqual(len(recorded), len(required))
