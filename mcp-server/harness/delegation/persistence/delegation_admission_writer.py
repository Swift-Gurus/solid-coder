"""Admits every invocation admitted by an include expansion in one transaction."""

from pathlib import Path

from harness.delegation.delegation_admission_storing import DelegationAdmissionStoring
from harness.delegation.delegation_attempt_factory import DelegationAttemptCreating
from harness.delegation.delegation_database import DelegationDatabaseOpening
from harness.delegation.delegation_record import DelegationRecord
from harness.delegation.persistence.delegation_current_records import (
    DelegationCurrentReading,
)
from harness.delegation.persistence.delegation_owner_records import (
    DelegationOwnerRecordsReading,
)
from harness.delegation.persistence.delegation_record_writes import (
    DelegationRecordWriting,
)
from harness.delegation.workflow_delegation_assignment import (
    WorkflowDelegationAssignment,
)
from harness.delegation.workflow_invocation import WorkflowInvocation
from harness.run.active_run_location import ActiveRunLocation

"""
solid-name: DelegationAdmissionWriter
solid-category: storage
solid-spec: [SPEC-080]
solid-description: Stores completed include coordinates atomically with the first generation of every invocation.
"""


class DelegationAdmissionWriter(DelegationAdmissionStoring):
    def __init__(
        self,
        database: DelegationDatabaseOpening,
        current: DelegationCurrentReading,
        owners: DelegationOwnerRecordsReading,
        writes: DelegationRecordWriting,
        attempts: DelegationAttemptCreating,
    ) -> None:
        self._database = database
        self._current = current
        self._owners = owners
        self._writes = writes
        self._attempts = attempts

    def admit(
        self,
        root: Path,
        project_identity: str,
        owner: ActiveRunLocation,
        coordinates: list[str],
        invocations: list[WorkflowInvocation],
    ) -> list[DelegationRecord]:
        if not coordinates:
            if not self._database.exists(root):
                return []
            with self._database.open(root) as connection:
                return self._current.owned_by(connection, owner.run_id)
        owner_path = str(owner.run_dir.resolve().relative_to(root.resolve()))
        with self._database.open(root, write=True) as connection:
            if self._owners.closure_in(connection, owner.run_id) is not None:
                return self._current.owned_by(connection, owner.run_id)
            for coordinate in coordinates:
                inserted = connection.execute(
                    "INSERT OR IGNORE INTO delegation_expansions VALUES (?, ?)",
                    (owner.run_id, coordinate),
                )
                if inserted.rowcount != 1:
                    continue
                for invocation in invocations:
                    if invocation.include_coordinate != coordinate:
                        continue
                    attempt = self._attempts.make(1)
                    record = DelegationRecord(
                        assignment=WorkflowDelegationAssignment(
                            assignment_id=attempt.delegation_id,
                            project_identity=project_identity,
                            parent_run_id=owner.run_id,
                            invocation=invocation,
                        ),
                        owner_path=owner_path,
                        attempt=attempt,
                    )
                    self._writes.insert(connection, record)
            return self._current.owned_by(connection, owner.run_id)
