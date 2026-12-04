"""Publishes one scored result and its deterministic audit events."""

from pathlib import Path
from typing import Protocol

from harness.rule.rule_result_event_publishing import RuleResultEventPublishing
from harness.rule.rule_review_result import RuleReviewResult
from harness.rule.rule_review_result_persisting import RuleReviewResultPersisting

"""
solid-name: FinalizedRuleResultPublishing
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for publishing validated scored rule results regardless of their execution ownership.
"""


class FinalizedRuleResultPublishing(Protocol):
    def publish(
        self,
        directory: Path,
        events_path: str,
        result: RuleReviewResult,
    ) -> None: ...


"""
solid-name: FinalizedRuleResultPublisher
solid-category: service
solid-spec: [SPEC-080]
solid-description: Persists a validated rule artifact and records its metric and exception audit events.
"""


class FinalizedRuleResultPublisher(FinalizedRuleResultPublishing):
    def __init__(
        self,
        artifacts: RuleReviewResultPersisting,
        audit: RuleResultEventPublishing,
    ) -> None:
        self._artifacts = artifacts
        self._audit = audit

    def publish(
        self, directory: Path, events_path: str, result: RuleReviewResult
    ) -> None:
        self._artifacts.persist(directory, result)
        self._audit.publish(events_path, result)
