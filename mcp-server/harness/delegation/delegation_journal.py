"""Records recoverable delegation ownership and attempt transitions."""

import sqlite3
from collections.abc import Callable
from dataclasses import replace
from pathlib import Path
from uuid import uuid4

from harness.delegation.delegation_admission_storing import DelegationAdmissionStoring
from harness.delegation.delegation_attempt import DelegationAttempt
from harness.delegation.delegation_database import DelegationDatabaseOpening
from harness.delegation.delegation_expansions_reading import DelegationExpansionsReading
from harness.delegation.delegation_history_reading import DelegationHistoryReading
from harness.delegation.delegation_owner_closing import DelegationOwnerClosing
from harness.delegation.delegation_owner_closure import DelegationOwnerClosure
from harness.delegation.delegation_publication_writing import (
    DelegationPublicationWriting,
)
from harness.delegation.delegation_reading import DelegationReading
from harness.delegation.delegation_record import DelegationRecord
from harness.delegation.delegation_transition_writing import DelegationTransitionWriting
from harness.delegation.session.session_work_reading import SessionWorkReading
from harness.delegation.subagent.subagent_offer_storing import SubagentOfferStoring
from harness.delegation.worker_mode import WorkerMode
from harness.delegation.workflow_delegation_assignment import (
    WorkflowDelegationAssignment,
)
from harness.delegation.workflow_invocation import WorkflowInvocation
from harness.rule.rule_review_result import RuleReviewResult
from harness.run.active_run_location import ActiveRunLocation
from harness.workflow.workflow_result_envelope import WorkflowResultEnvelope
from pydantic import TypeAdapter

"""
solid-name: DelegationJournal
solid-category: storage
solid-spec: [SPEC-080]
solid-description: Stores each completed include expansion and owns the atomic transitions of a delegation attempt.
"""


class DelegationJournal(
    DelegationAdmissionStoring,
    DelegationReading,
    DelegationTransitionWriting,
    DelegationHistoryReading,
    DelegationExpansionsReading,
    DelegationPublicationWriting,
    DelegationOwnerClosing,
    SessionWorkReading,
    SubagentOfferStoring,
):
    def __init__(
        self,
        database: DelegationDatabaseOpening,
        codec: TypeAdapter[DelegationRecord],
        clock: Callable[[], float],
    ) -> None:
        self._database = database
        self._codec = codec
        self._clock = clock

    def admit(
        self,
        root: Path,
        project_identity: str,
        owner: ActiveRunLocation,
        coordinates: list[str],
        invocations: list[WorkflowInvocation],
    ) -> list[DelegationRecord]:
        if not coordinates:
            return self.owned_by(root, owner.run_id)
        owner_path = str(owner.run_dir.resolve().relative_to(root.resolve()))
        with self._database.open(root, write=True) as connection:
            if self._closure(connection, owner.run_id) is not None:
                return self._read_owned(connection, owner.run_id)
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
                    attempt = self._make_attempt(1)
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
                    self._insert(connection, record)
            return self._read_owned(connection, owner.run_id)

    def by_token(self, root: Path, delegation_id: str) -> DelegationRecord | None:
        return self._find(
            root,
            "SELECT record FROM delegations WHERE delegation_id = ?",
            delegation_id,
        )

    def by_child(self, root: Path, run_id: str) -> DelegationRecord | None:
        record = self._find(
            root, "SELECT record FROM delegations WHERE child_run_id = ?", run_id
        )
        return record if record is not None and record.attempt.provisioned else None

    def offer(
        self, root: Path, owner_id: str, limit: int | None
    ) -> list[DelegationRecord]:
        with self._database.open(root, write=True) as connection:
            if self._closure(connection, owner_id) is not None:
                return []
            eligible = [
                record
                for record in self._read_owned(connection, owner_id)
                if record.assignment.invocation.worker_mode is WorkerMode.SUBAGENT
                and record.attempt.status in {"queued", "started"}
            ]
            capacity = len(eligible) if limit is None else limit
            active = sum(record.attempt.status == "started" for record in eligible)
            reserved = [
                record
                for record in eligible
                if record.attempt.status == "queued"
                and record.attempt.offered_at is not None
            ]
            new = [
                record
                for record in eligible
                if record.attempt.status == "queued"
                and record.attempt.offered_at is None
            ]
            slots = max(0, capacity - active)
            offered = reserved[:slots]
            for record in new[: max(0, slots - len(reserved))]:
                prepared = replace(
                    record, attempt=replace(record.attempt, offered_at=self._clock())
                )
                self._update(connection, prepared)
                offered.append(prepared)
            return offered

    def reject_offer(
        self,
        root: Path,
        owner_id: str,
        token: str,
        reason: str,
        *,
        require_offer: bool = True,
    ) -> bool:
        with self._database.open(root, write=True) as connection:
            record = self._current(connection, token)
            if (
                record is None
                or record.assignment.parent_run_id != owner_id
                or record.assignment.invocation.worker_mode is not WorkerMode.SUBAGENT
                or record.attempt.status != "queued"
                or require_offer
                and record.attempt.offered_at is None
                or self._closure(connection, owner_id) is not None
            ):
                return False
            self._update(
                connection,
                replace(
                    record,
                    attempt=replace(record.attempt, status="failed", failure=reason),
                ),
            )
            return True

    def active_sessions(self, root: Path) -> list[DelegationRecord]:
        if not self._database.exists(root):
            return []
        with self._database.open(root) as connection:
            rows = connection.execute(
                """SELECT record FROM delegations
                    WHERE status IN ('queued', 'started') ORDER BY rowid"""
            )
            records = [self._codec.validate_json(row[0]) for row in rows]
        return [
            record
            for record in records
            if record.assignment.invocation.worker_mode is WorkerMode.SESSION
        ]

    def owned_by(self, root: Path, parent_id: str) -> list[DelegationRecord]:
        if not self._database.exists(root):
            return []
        with self._database.open(root) as connection:
            return self._read_owned(connection, parent_id)

    def history(self, root: Path, parent_id: str) -> list[DelegationRecord]:
        if not self._database.exists(root):
            return []
        with self._database.open(root) as connection:
            rows = connection.execute(
                "SELECT record FROM delegations WHERE owner_id = ? ORDER BY rowid",
                (parent_id,),
            )
            return [self._codec.validate_json(row[0]) for row in rows]

    def expansions(self, root: Path, run_id: str) -> set[str]:
        if not self._database.exists(root):
            return set()
        with self._database.open(root) as connection:
            rows = connection.execute(
                "SELECT include_coordinate FROM delegation_expansions WHERE owner_id = ?",
                (run_id,),
            )
            return {row[0] for row in rows}

    def closure(self, root: Path, run_id: str) -> DelegationOwnerClosure | None:
        if not self._database.exists(root):
            return None
        with self._database.open(root) as connection:
            return self._closure(connection, run_id)

    def close_owner(
        self, root: Path, run_id: str, outcome: DelegationOwnerClosure
    ) -> None:
        with self._database.open(root, write=True) as connection:
            self._close_tree(connection, run_id, outcome)

    def _close_tree(
        self,
        connection: sqlite3.Connection,
        owner_id: str,
        outcome: DelegationOwnerClosure,
    ) -> None:
        pending = [owner_id]
        while pending:
            current = pending.pop()
            result = connection.execute(
                "INSERT OR IGNORE INTO delegation_closures VALUES (?, ?, ?)",
                (current, outcome.status, outcome.reason),
            )
            if result.rowcount != 1:
                continue
            for record in self._read_owned(connection, current):
                if record.attempt.status in {"queued", "started", "failed"}:
                    self._update(
                        connection,
                        replace(
                            record,
                            attempt=replace(
                                record.attempt,
                                status="cancelled",
                                failure=outcome.reason,
                            ),
                        ),
                    )
                    pending.append(record.attempt.child_run_id)

    def accept(
        self,
        root: Path,
        token: str,
        child_run_id: str,
        result: WorkflowResultEnvelope | None,
        review: RuleReviewResult | None = None,
    ) -> bool:
        with self._database.open(root, write=True) as connection:
            record = self._current(connection, token)
            if (
                record is None
                or record.attempt.status != "started"
                or record.attempt.child_run_id != child_run_id
                or self._closure(connection, record.assignment.parent_run_id)
                is not None
            ):
                return False
            status = "accepted" if result is not None else "skipped"
            self._update(
                connection,
                replace(
                    record,
                    attempt=replace(
                        record.attempt, status=status, result=result, review=review
                    ),
                ),
            )
            return True

    def started(self, root: Path, token: str) -> bool:
        return self._transition(root, token, "started", ("queued", "started"))

    def failed(self, root: Path, token: str, reason: str) -> bool:
        return self._transition(root, token, "failed", ("queued", "started"), reason)

    def retry(self, root: Path, token: str) -> DelegationRecord | None:
        with self._database.open(root, write=True) as connection:
            record = self._current(connection, token)
            if (
                record is None
                or record.attempt.status != "failed"
                or self._closure(connection, record.assignment.parent_run_id)
                is not None
            ):
                return None
            replacement = replace(
                record, attempt=self._make_attempt(record.attempt.generation + 1)
            )
            self._insert(connection, replacement)
            return replacement

    def _transition(
        self,
        root: Path,
        token: str,
        status: str,
        expected: tuple[str, ...],
        failure: str | None = None,
    ) -> bool:
        with self._database.open(root, write=True) as connection:
            record = self._current(connection, token)
            if (
                record is None
                or record.attempt.status not in expected
                or self._closure(connection, record.assignment.parent_run_id)
                is not None
            ):
                return False
            outcome = replace(
                record,
                attempt=replace(
                    record.attempt,
                    status=status,
                    failure=failure,
                    provisioned=record.attempt.provisioned or status == "started",
                    started_at=(
                        self._clock()
                        if status == "started" and record.attempt.started_at is None
                        else record.attempt.started_at
                    ),
                ),
            )
            self._update(connection, outcome)
            if status == "failed" and record.attempt.provisioned:
                self._close_tree(
                    connection,
                    record.attempt.child_run_id,
                    DelegationOwnerClosure(
                        "cancelled", failure or "Owning delegation failed"
                    ),
                )
            return True

    def _update(self, connection: sqlite3.Connection, record: DelegationRecord) -> None:
        connection.execute(
            "UPDATE delegations SET status = ?, record = ? WHERE delegation_id = ?",
            (
                record.attempt.status,
                self._codec.dump_json(record),
                record.attempt.delegation_id,
            ),
        )

    def _closure(
        self, connection: sqlite3.Connection, run_id: str
    ) -> DelegationOwnerClosure | None:
        row = connection.execute(
            "SELECT status, reason FROM delegation_closures WHERE owner_id = ?",
            (run_id,),
        ).fetchone()
        return DelegationOwnerClosure(*row) if row is not None else None

    def _current(
        self, connection: sqlite3.Connection, token: str
    ) -> DelegationRecord | None:
        row = connection.execute(
            """
            SELECT active.record FROM delegations AS active
            WHERE active.delegation_id = ? AND NOT EXISTS (
                SELECT 1 FROM delegations AS newer
                WHERE newer.assignment_id = active.assignment_id
                  AND newer.generation > active.generation
            )
            """,
            (token,),
        ).fetchone()
        return self._codec.validate_json(row[0]) if row is not None else None

    def _find(self, root: Path, query: str, value: str) -> DelegationRecord | None:
        if not self._database.exists(root):
            return None
        with self._database.open(root) as connection:
            row = connection.execute(query, (value,)).fetchone()
        return self._codec.validate_json(row[0]) if row is not None else None

    def _read_owned(
        self, connection: sqlite3.Connection, parent_id: str
    ) -> list[DelegationRecord]:
        rows = connection.execute(
            """
            SELECT active.record FROM delegations AS active
            WHERE active.owner_id = ? AND NOT EXISTS (
                SELECT 1 FROM delegations AS newer
                WHERE newer.assignment_id = active.assignment_id
                  AND newer.generation > active.generation
            )
            ORDER BY (SELECT first.rowid FROM delegations AS first
                      WHERE first.assignment_id = active.assignment_id AND first.generation = 1)
            """,
            (parent_id,),
        )
        return [self._codec.validate_json(row[0]) for row in rows]

    def _insert(self, connection: sqlite3.Connection, record: DelegationRecord) -> None:
        attempt = record.attempt
        assignment = record.assignment
        connection.execute(
            "INSERT INTO delegations VALUES (?, ?, ?, ?, ?, ?, ?)",
            (
                attempt.delegation_id,
                attempt.child_run_id,
                assignment.parent_run_id,
                assignment.assignment_id,
                attempt.generation,
                attempt.status,
                self._codec.dump_json(record),
            ),
        )

    def _make_attempt(self, generation: int) -> DelegationAttempt:
        return DelegationAttempt(
            delegation_id=uuid4().hex,
            child_run_id=uuid4().hex,
            generation=generation,
            admitted_at=self._clock(),
        )
