"""Publishes the authoritative result of an open, provisioned generation."""

from dataclasses import replace
from pathlib import Path

from harness.delegation.delegation_attempt_status import DelegationAttemptStatus
from harness.delegation.delegation_database import DelegationDatabaseOpening
from harness.delegation.delegation_publication_writing import (
    DelegationPublicationWriting,
)
from harness.delegation.persistence.delegation_open_attempts import (
    DelegationOpenAttemptReading,
)
from harness.delegation.persistence.delegation_record_writes import (
    DelegationRecordWriting,
)
from harness.rule.rule_review_result import RuleReviewResult
from harness.workflow.workflow_result_envelope import WorkflowResultEnvelope

"""
solid-name: DelegationPublicationWriter
solid-category: storage
solid-spec: [SPEC-080]
solid-description: Fences publication by current generation and assigned child identity.
"""


class DelegationPublicationWriter(DelegationPublicationWriting):
    def __init__(
        self,
        database: DelegationDatabaseOpening,
        current: DelegationOpenAttemptReading,
        writes: DelegationRecordWriting,
    ) -> None:
        self._database = database
        self._current = current
        self._writes = writes

    def accept(
        self,
        root: Path,
        token: str,
        child_run_id: str,
        result: WorkflowResultEnvelope | None,
        review: RuleReviewResult | None = None,
    ) -> bool:
        with self._database.open(root, write=True) as connection:
            record = self._current.current(connection, token)
            if (
                record is None
                or record.attempt.status != DelegationAttemptStatus.STARTED
                or record.attempt.child_run_id != child_run_id
            ):
                return False
            status = (
                DelegationAttemptStatus.ACCEPTED
                if result is not None
                else DelegationAttemptStatus.SKIPPED
            )
            self._writes.update(
                connection,
                replace(
                    record,
                    attempt=replace(
                        record.attempt, status=status, result=result, review=review
                    ),
                ),
            )
            return True
