"""Reads saved live review artifacts through production parsers and models."""

from collections import defaultdict
from pathlib import Path

import yaml
from harness.review.review_result import ReviewResult
from harness.run.event_replayer import EventParser

from testSupport.harness.evidence.live_gate_event import LiveGateEvent

"""
solid-name: LiveReviewEvidenceReader
solid-category: unit-test
solid-spec: [SPEC-039]
solid-description: Reads typed saved execution and scoring evidence for live-review assertions.
"""


class LiveReviewEvidenceReader:
    def read(
        self,
        directory: Path,
        source: str,
        workflow: str | None = None,
        source_index: int = 0,
    ) -> dict:
        parser = EventParser()
        events = parser.parse((directory / "events.jsonl").read_text().splitlines())
        if not events or events[-1].get("event") != "run_completed":
            raise AssertionError(
                "Expected run_completed before reading scored review results"
            )
        review = ReviewResult.model_validate_json(
            (directory / "results/review/result.json").read_text()
        )
        child_events = [
            child
            for event in events
            if event["event"] == "delegation_accepted"
            for child in parser.parse(
                (directory / event["log_dir"] / "events.jsonl").read_text().splitlines()
            )
        ]
        completed = [
            LiveGateEvent.model_validate(event)
            for event in events + child_events
            if event.get("event") == "step_completed"
        ]
        matches = (
            [
                rule
                for rule in review.rule_results
                if rule.workflow_id == workflow
                and rule.provenance.source_index == source_index
            ]
            if workflow
            else review.rule_results[:1]
        )
        if len(matches) != 1:
            raise AssertionError(
                f"Expected one result for {workflow}, source {source_index}; got {len(matches)}"
            )
        rule = matches[0]
        scoped = (
            [
                event
                for event in completed
                if event.workflow_instance_id == rule.rule_instance_id
            ]
            if workflow
            else completed
        )
        steps = defaultdict(list)
        for event in scoped:
            steps[event.local_step_id].append(event.model_dump(mode="json"))
        for group in steps.values():
            group.sort(key=lambda event: event.get("iteration_index") or 0)
        return {
            "review": review.model_dump(mode="json"),
            "rule": rule.model_dump(mode="json"),
            "steps": dict(steps),
            "events": [event.model_dump(mode="json") for event in completed],
            "audit": events,
            "source": source,
            "workflow": yaml.safe_load((directory / "workflow.yaml").read_text()),
        }
