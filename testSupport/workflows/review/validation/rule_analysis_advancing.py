"""Defines answering of the analysis steps of a started rule workflow."""

from typing import Protocol

from harness.flow.flow_start_result import FlowStartResult

from testSupport.workflows.review.validation.rule_workflow_checkpoint import (
    RuleWorkflowCheckpoint,
)

"""
solid-name: RuleAnalysisAdvancing
solid-category: abstraction
solid-spec: [SPEC-083]
solid-description: Contract for answering the analysis steps of a started rule workflow while recording the prompts and steps observed.
"""


class RuleAnalysisAdvancing(Protocol):
    def advance_through_analysis(
        self, started: FlowStartResult
    ) -> RuleWorkflowCheckpoint: ...
