"""Defines starting of a rule workflow for the scenario's review unit."""

from typing import Protocol

from harness.flow.flow_start_result import FlowStartResult

from testSupport.workflows.review.validation.rule_review_unit_fixture import (
    RuleReviewUnitFixture,
)

"""
solid-name: RuleWorkflowStarting
solid-category: abstraction
solid-spec: [SPEC-083]
solid-description: Contract for starting a rule workflow run for a scenario's review unit or for a replacement source.
"""


class RuleWorkflowStarting(Protocol):
    def fixture(self) -> RuleReviewUnitFixture: ...

    def start(self) -> FlowStartResult: ...

    def start_for(self, source: str) -> FlowStartResult: ...
