"""Reads terminal child state and evaluates its declared workflow outputs."""

from pathlib import Path
from typing import Protocol

from harness.delegation.delegated_child_result import DelegatedChildResult
from harness.delegation.delegated_rule_result_reader import DelegatedRuleResultReading
from harness.delegation.delegation_record import DelegationRecord
from harness.flow.flow_loading import FlowLoading
from harness.flow.flow_validation_error import FlowValidationError
from harness.interpolation.interpolation_error import InterpolationError
from harness.run.event_replaying import EventReplaying
from harness.run.run_context_building import RunContextBuilding
from harness.workflow.workflow_output_values_resolver import (
    RootWorkflowOutputValuesResolving,
)
from harness.workflow.workflow_result_envelope import WorkflowResultEnvelope
from pydantic import ValidationError

"""
solid-name: DelegatedChildResultReading
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for reading the authoritative workflow outcome of a claimed delegation.
"""


class DelegatedChildResultReading(Protocol):
    def read(
        self, record: DelegationRecord, directory: Path
    ) -> DelegatedChildResult: ...


"""
solid-name: DelegatedChildResultReader
solid-category: service
solid-spec: [SPEC-080]
solid-description: Validates a claimed child's replayed terminal identity and projects its declared root outputs.
"""


class DelegatedChildResultReader(DelegatedChildResultReading):
    def __init__(
        self,
        replay: EventReplaying,
        loader: FlowLoading,
        contexts: RunContextBuilding,
        outputs: RootWorkflowOutputValuesResolving,
        reviews: DelegatedRuleResultReading,
    ) -> None:
        self._replay = replay
        self._loader = loader
        self._contexts = contexts
        self._outputs = outputs
        self._reviews = reviews

    def read(self, record: DelegationRecord, directory: Path) -> DelegatedChildResult:
        attempt = record.attempt
        state = self._replay.replay(str(directory / "events.jsonl"))
        if (
            state.run_id != attempt.child_run_id
            or state.delegation_id != attempt.delegation_id
        ):
            return DelegatedChildResult()
        if state.status in {"failed", "timed_out", "cancelled"}:
            reason = next(reversed(state.rejection_reasons.values()), None)
            failure = f"Child workflow {state.status}"
            return DelegatedChildResult(
                terminal=True, failure=f"{failure}: {reason}" if reason else failure
            )
        if state.status != "done":
            return DelegatedChildResult()
        if (
            state.workflow_condition_decision is not None
            and not state.workflow_condition_decision.matched
        ):
            return DelegatedChildResult(terminal=True)
        invocation = record.assignment.invocation
        try:
            flow = self._loader.load(str(directory / "workflow.yaml"), [])
            if (
                invocation.target.workflow_id is not None
                and flow.workflow_id != invocation.target.workflow_id
            ):
                raise FlowValidationError(
                    "Child workflow identity does not match its assignment"
                )
            context = self._contexts.build(invocation.params, state)
            outputs = self._outputs.resolve_root(
                invocation.instance_id,
                flow.outputs,
                context,
            )
            review = self._reviews.read(directory, record, flow, state, context)
        except (
            FlowValidationError,
            InterpolationError,
            ValidationError,
            OSError,
        ) as error:
            return DelegatedChildResult(terminal=True, failure=str(error))
        return DelegatedChildResult(
            terminal=True,
            review=review,
            result=WorkflowResultEnvelope(
                invocation.instance_id, invocation.item, outputs
            ),
        )
