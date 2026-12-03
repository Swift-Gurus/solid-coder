"""Projects journal state into workflow readiness and result visibility."""

from typing import Protocol

from harness.delegation.delegation_expansions_reading import DelegationExpansionsReading
from harness.delegation.delegation_reading import DelegationReading
from harness.delegation.delegation_run_state import DelegationRunState
from harness.rule.rule_review_result import RuleReviewResult
from harness.run.runs_base_dir_resolving import RunsBaseDirResolving
from harness.workflow.workflow_result_envelope import WorkflowResultEnvelope

"""
solid-name: DelegationStateReading
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for reading a workflow owner's durable delegation state.
"""


class DelegationStateReading(Protocol):
    def read(self, owner_id: str) -> DelegationRunState: ...


"""
solid-name: DelegationStateReader
solid-category: service
solid-spec: [SPEC-080]
solid-description: Derives ready aliases and ordered published outputs from the latest fenced attempts.
"""


class DelegationStateReader(DelegationStateReading):
    def __init__(
        self,
        root: RunsBaseDirResolving,
        records: DelegationReading,
        expansions: DelegationExpansionsReading,
        max_attempts: int,
    ) -> None:
        self._root = root
        self._records = records
        self._expansions = expansions
        self._max_attempts = max_attempts

    def read(self, owner_id: str) -> DelegationRunState:
        root = self._root.resolve()
        expanded = self._expansions.expansions(root, owner_id)
        records = self._records.owned_by(root, owner_id)
        closure = self._expansions.closure(root, owner_id)
        incomplete = set()
        results: dict[str, list[WorkflowResultEnvelope]] = {}
        reviews: list[RuleReviewResult] = []
        active = 0
        exhausted = []
        for record in records:
            attempt = record.attempt
            alias = record.assignment.invocation.include_coordinate
            if attempt.status not in {"accepted", "skipped"}:
                incomplete.add(alias)
            if attempt.status == "accepted" and attempt.result is not None:
                results.setdefault(alias, []).append(attempt.result)
                if attempt.review is not None:
                    reviews.append(attempt.review)
            if attempt.status in {"queued", "started"} or (
                attempt.status == "failed" and attempt.generation < self._max_attempts
            ):
                active += 1
            if attempt.status == "failed" and attempt.generation >= self._max_attempts:
                exhausted.append(record)
        return DelegationRunState(
            expanded=expanded,
            completed=expanded - incomplete,
            results=results,
            reviews=reviews,
            outstanding=active,
            failure=exhausted[0] if exhausted else None,
            closure=closure,
        )
