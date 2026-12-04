"""Rebinds a completed delegated rule review to its original parent identity."""

from pathlib import Path
from typing import Protocol

from harness.delegation.delegation_record import DelegationRecord
from harness.flow.flow_def import FlowDef
from harness.flow.flow_validation_error import FlowValidationError
from harness.review.review_result_artifact_reader import ReviewResultArtifactReading
from harness.rule.rule_execution_instances_resolving import (
    RuleExecutionInstancesResolving,
)
from harness.rule.rule_review_provenance import RuleReviewProvenance
from harness.rule.rule_review_result import RuleReviewResult
from harness.run.run_state import RunState
from harness.workflow.workflow_run_context import WorkflowRunContext
from review.review_unit_source_identity_resolver import (
    ReviewUnitSourceIdentityResolving,
)

"""
solid-name: DelegatedRuleResultReading
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for validating and rebinding one delegated rule report to its parent include instance.
"""


class DelegatedRuleResultReading(Protocol):
    def read(
        self,
        directory: Path,
        record: DelegationRecord,
        flow: FlowDef,
        state: RunState,
        context: WorkflowRunContext,
    ) -> RuleReviewResult | None: ...


"""
solid-name: DelegatedRuleResultReader
solid-category: service
solid-spec: [SPEC-080]
solid-description: Preserves a child's scored observations while adapting its report to the inline include's provenance and identity.
"""


class DelegatedRuleResultReader(DelegatedRuleResultReading):
    def __init__(
        self,
        artifacts: ReviewResultArtifactReading,
        identities: ReviewUnitSourceIdentityResolving,
        instances: RuleExecutionInstancesResolving,
    ) -> None:
        self._artifacts = artifacts
        self._identities = identities
        self._instances = instances

    def read(
        self,
        directory: Path,
        record: DelegationRecord,
        flow: FlowDef,
        state: RunState,
        context: WorkflowRunContext,
    ) -> RuleReviewResult | None:
        if flow.rule is None:
            return None
        child_id = record.attempt.child_run_id
        try:
            review = self._artifacts.read(directory)
        except FileNotFoundError:
            if self._instances.resolve(flow, state, child_id):
                raise FlowValidationError(
                    f"Completed rule '{flow.workflow_id}' has no review report"
                )
            return None
        rule = next(
            (
                result
                for result in review.rule_results
                if result.rule_instance_id == child_id
                and result.workflow_id == flow.workflow_id
                and result.provenance.kind == "root"
            ),
            None,
        )
        if rule is None or review.workflow_id != flow.workflow_id:
            raise FlowValidationError(
                "Delegated rule report does not identify the assigned child"
            )
        invocation = record.assignment.invocation
        return rule.model_copy(
            update={
                "rule_instance_id": invocation.instance_id,
                "provenance": RuleReviewProvenance(
                    kind="included",
                    scope_identity=invocation.include_coordinate,
                    source_index=invocation.source_order,
                    source_unit=self._identities.resolve(context.parameters),
                ),
            }
        )
