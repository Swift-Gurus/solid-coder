"""Exposes the stable delegation journal API through focused persistence roles."""

from pathlib import Path

from harness.delegation.delegation_admission_storing import DelegationAdmissionStoring
from harness.delegation.delegation_attempt_status import (
    IN_FLIGHT_STATUSES,
    DelegationAttemptStatus,
)
from harness.delegation.delegation_expansions_reading import DelegationExpansionsReading
from harness.delegation.delegation_history_reading import DelegationHistoryReading
from harness.delegation.delegation_owner_closing import DelegationOwnerClosing
from harness.delegation.delegation_owner_closure import DelegationOwnerClosure
from harness.delegation.delegation_publication_writing import (
    DelegationPublicationWriting,
)
from harness.delegation.delegation_reading import DelegationReading
from harness.delegation.delegation_record import DelegationRecord
from harness.delegation.delegation_retry_writing import DelegationRetryWriting
from harness.delegation.persistence.delegation_failure_writer import (
    DelegationFailureWriting,
)
from harness.delegation.persistence.delegation_start_writer import (
    DelegationStartWriting,
)
from harness.delegation.session.session_work_reading import SessionWorkReading
from harness.delegation.subagent.subagent_offer_storing import SubagentOfferStoring
from harness.delegation.workflow_invocation import WorkflowInvocation
from harness.rule.rule_review_result import RuleReviewResult
from harness.run.active_run_location import ActiveRunLocation
from harness.workflow.workflow_result_envelope import WorkflowResultEnvelope

"""
solid-name: DelegationJournal
solid-category: facade
solid-spec: [SPEC-080]
solid-description: Provides project-local delegation admission, queries, and lifecycle persistence.
"""


class DelegationJournal(
    DelegationAdmissionStoring,
    DelegationReading,
    DelegationHistoryReading,
    DelegationExpansionsReading,
    DelegationOwnerClosing,
    DelegationPublicationWriting,
    DelegationStartWriting,
    DelegationFailureWriting,
    DelegationRetryWriting,
    SessionWorkReading,
    SubagentOfferStoring,
):
    def __init__(
        self,
        admission: DelegationAdmissionStoring,
        records: DelegationReading,
        histories: DelegationHistoryReading,
        owners: DelegationExpansionsReading,
        closures: DelegationOwnerClosing,
        publication: DelegationPublicationWriting,
        starts: DelegationStartWriting,
        failures: DelegationFailureWriting,
        retries: DelegationRetryWriting,
        sessions: SessionWorkReading,
        offers: SubagentOfferStoring,
    ) -> None:
        self._admission = admission
        self._records = records
        self._histories = histories
        self._owners = owners
        self._closures = closures
        self._publication = publication
        self._starts = starts
        self._failures = failures
        self._retries = retries
        self._sessions = sessions
        self._offers = offers

    def admit(
        self,
        root: Path,
        project_identity: str,
        owner: ActiveRunLocation,
        coordinates: list[str],
        invocations: list[WorkflowInvocation],
    ) -> list[DelegationRecord]:
        return self._admission.admit(
            root, project_identity, owner, coordinates, invocations
        )

    def by_token(self, root: Path, delegation_id: str) -> DelegationRecord | None:
        return self._records.by_token(root, delegation_id)

    def by_child(self, root: Path, run_id: str) -> DelegationRecord | None:
        return self._records.by_child(root, run_id)

    def owned_by(self, root: Path, parent_id: str) -> list[DelegationRecord]:
        return self._records.owned_by(root, parent_id)

    def history(self, root: Path, parent_id: str) -> list[DelegationRecord]:
        return self._histories.history(root, parent_id)

    def expansions(self, root: Path, run_id: str) -> set[str]:
        return self._owners.expansions(root, run_id)

    def closure(self, root: Path, run_id: str) -> DelegationOwnerClosure | None:
        return self._owners.closure(root, run_id)

    def close_owner(
        self, root: Path, run_id: str, outcome: DelegationOwnerClosure
    ) -> None:
        self._closures.close_owner(root, run_id, outcome)

    def accept(
        self,
        root: Path,
        token: str,
        child_run_id: str,
        result: WorkflowResultEnvelope | None,
        review: RuleReviewResult | None = None,
    ) -> bool:
        return self._publication.accept(root, token, child_run_id, result, review)

    def started(self, root: Path, token: str) -> bool:
        return self._starts.started(root, token)

    def failed(self, root: Path, token: str, reason: str) -> bool:
        return self._failures.failed(root, token, reason)

    def retry(self, root: Path, token: str) -> DelegationRecord | None:
        return self._retries.retry(root, token)

    def active_sessions(self, root: Path) -> list[DelegationRecord]:
        return self._sessions.sessions(root)

    def sessions(
        self,
        root: Path,
        statuses: tuple[DelegationAttemptStatus, ...] = IN_FLIGHT_STATUSES,
    ) -> list[DelegationRecord]:
        return self._sessions.sessions(root, statuses)

    def offer(
        self, root: Path, owner_id: str, limit: int | None
    ) -> list[DelegationRecord]:
        return self._offers.offer(root, owner_id, limit)

    def reject_offer(
        self,
        root: Path,
        owner_id: str,
        token: str,
        reason: str,
        *,
        require_offer: bool = True,
    ) -> bool:
        return self._offers.reject_offer(
            root, owner_id, token, reason, require_offer=require_offer
        )
