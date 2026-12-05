"""Builds live review invocations from explicit arguments and fixture expectations."""

from collections.abc import Callable
from pathlib import Path
from unittest import TestCase

from harness.workflow.workflow_source import WorkflowSource

from testSupport.harness.live_review.assertions.expectation import LiveReviewExpectation
from testSupport.harness.live_review.gate.solid_gate_on_write_e2e_live_base import (
    SolidGateOnWriteE2ELiveBase,
)
from testSupport.harness.live_selection.case_definition import LiveCaseDefinition
from testSupport.harness.principle.models import ModelProfile

PARALLEL_REVIEW_WORKFLOW = "solid-file-review-parallel"

"""
solid-name: LiveReviewCaseFactory
solid-category: unit-test
solid-spec: [SPEC-039]
solid-description: Builds validated live review test invocations for selected workflows, source fixtures, expectation files and write-gate modes.
"""


class LiveReviewCaseFactory:
    def __init__(
        self,
        root: Path,
        build: Callable[[LiveCaseDefinition, ModelProfile], TestCase],
        load: Callable[[Path, str | None], LiveReviewExpectation],
        find_workflow: Callable[[str], WorkflowSource | None],
    ) -> None:
        self._root = root
        self._build = build
        self._load = load
        self._find_workflow = find_workflow

    def create(
        self, workflows: tuple[str, ...], fixture: Path, expectations: tuple[Path, ...]
    ) -> LiveCaseDefinition:
        if not workflows or len(set(workflows)) != len(workflows):
            raise ValueError("Select one or more distinct workflow IDs")
        if any(self._find_workflow(workflow) is None for workflow in workflows):
            raise ValueError(f"Unknown workflow selection: {workflows}")
        if len(expectations) != len(workflows):
            raise ValueError("Provide one expectation path per selected workflow")
        fixture = (self._root / fixture).resolve()
        if fixture.is_dir():
            candidates = [fixture / (fixture.name + ".swift"), fixture / "source.swift"]
            matches = [candidate for candidate in candidates if candidate.is_file()]
            if len(matches) != 1:
                raise ValueError(
                    "Select the primary source file explicitly for this fixture directory"
                )
            fixture = matches[0]
        if not fixture.is_file():
            raise ValueError(f"Fixture source does not exist: {fixture}")
        paths = tuple((self._root / path).resolve() for path in expectations)
        for workflow, path in zip(workflows, paths, strict=True):
            expected = self._load(path, workflow)
            if expected.rule is None and not expected.checks:
                raise ValueError(f"No review expectations for {workflow}: {path}")
        return LiveCaseDefinition(
            id=",".join(workflows) + ":" + fixture.stem,
            category="live_rule_debug",
            workflow=",".join(workflows),
            fixture=fixture,
            case_type=SolidGateOnWriteE2ELiveBase,
            method="runTest",
            execution="aggregate",
            configuration={"WORKFLOWS": workflows, "EXPECTATION_PATHS": paths},
            case_builder=self._build,
        )

    def gate(
        self,
        mode: str,
        fixture: Path,
        expectation: Path,
        submission_format: str | None = None,
        *,
        parallel_delegate: str | None = None,
    ) -> LiveCaseDefinition:
        if mode not in {"legacy", "workflow"}:
            raise ValueError(f"Unknown write-gate mode: {mode}")
        effective_format = submission_format or (
            "flat_array" if mode == "workflow" else "nested"
        )
        fixture = (self._root / fixture).resolve()
        expectation = (self._root / expectation).resolve()
        if not fixture.is_file():
            raise ValueError(f"Fixture source does not exist: {fixture}")
        expected = self._load(expectation, None)
        if expected.decision not in {"allow", "deny"} or not expected.unit_names:
            raise ValueError(
                "Gate expectations require a decision and normalized unit names"
            )
        case_mode = f"parallel-{parallel_delegate}" if parallel_delegate else mode
        return LiveCaseDefinition(
            id=f"gate:{case_mode}:"
            + ("flat:" if submission_format == "flat_array" else "")
            + fixture.stem,
            category="live_protocol_debug"
            if submission_format == "flat_array" or parallel_delegate
            else "live_gate",
            workflow=PARALLEL_REVIEW_WORKFLOW if parallel_delegate else None,
            fixture=fixture,
            case_type=SolidGateOnWriteE2ELiveBase,
            method="runTest",
            execution="aggregate"
            if mode == "workflow" and not parallel_delegate
            else None,
            configuration={
                "HEALTH_CHECK_MODE": mode,
                "SUBMISSION_FORMAT": effective_format,
                "EXPECTED_DECISION": expected.decision,
                "EXPECTATION_PATHS": (expectation,),
                **(
                    {"PARALLEL_DELEGATE": parallel_delegate}
                    if parallel_delegate
                    else {}
                ),
            },
            case_builder=self._build,
        )
