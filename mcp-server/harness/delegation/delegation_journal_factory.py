"""Composes the project-local delegation journal roles."""

from collections.abc import Callable
from time import time
from uuid import uuid4

from harness.delegation.delegation_attempt_factory import DelegationAttemptFactory
from harness.delegation.delegation_database import DelegationDatabase
from harness.delegation.delegation_journal import DelegationJournal
from harness.delegation.delegation_record import DelegationRecord
from harness.delegation.persistence.delegation_active_attempt_writer import (
    DelegationActiveAttemptWriter,
)
from harness.delegation.persistence.delegation_admission_writer import (
    DelegationAdmissionWriter,
)
from harness.delegation.persistence.delegation_attempt_reader import (
    DelegationAttemptReader,
)
from harness.delegation.persistence.delegation_current_records import (
    DelegationCurrentRecords,
)
from harness.delegation.persistence.delegation_failure_writer import (
    DelegationFailureWriter,
)
from harness.delegation.persistence.delegation_history_reader import (
    DelegationHistoryReader,
)
from harness.delegation.persistence.delegation_open_attempts import (
    DelegationOpenAttempts,
)
from harness.delegation.persistence.delegation_owner_records import (
    DelegationOwnerRecords,
)
from harness.delegation.persistence.delegation_owner_state_reader import (
    DelegationOwnerStateReader,
)
from harness.delegation.persistence.delegation_owner_writer import DelegationOwnerWriter
from harness.delegation.persistence.delegation_publication_writer import (
    DelegationPublicationWriter,
)
from harness.delegation.persistence.delegation_record_rows import DelegationRecordRows
from harness.delegation.persistence.delegation_record_writes import (
    DelegationRecordWrites,
)
from harness.delegation.persistence.delegation_retry_writer import DelegationRetryWriter
from harness.delegation.persistence.delegation_start_writer import DelegationStartWriter
from harness.delegation.persistence.delegation_tree_writer import DelegationTreeWriter
from harness.delegation.session.session_work_reader import SessionWorkReader
from harness.delegation.subagent.subagent_offer_store import SubagentOfferStore
from pydantic import TypeAdapter

"""
solid-name: DelegationJournalFactory
solid-category: factory
solid-spec: [SPEC-080]
solid-description: Provides project-local delegation persistence.
"""


class DelegationJournalFactory:
    def make(self, clock: Callable[[], float] = time) -> DelegationJournal:
        database = DelegationDatabase()
        codec = TypeAdapter(DelegationRecord)
        rows = DelegationRecordRows(codec)
        current = DelegationCurrentRecords(rows)
        owner_records = DelegationOwnerRecords()
        owners = DelegationOwnerStateReader(database, owner_records)
        open_attempts = DelegationOpenAttempts(current, owner_records)
        writes = DelegationRecordWrites(codec)
        tree = DelegationTreeWriter(current, writes)
        closures = DelegationOwnerWriter(database, tree)
        active = DelegationActiveAttemptWriter(database, open_attempts)
        attempts = DelegationAttemptFactory(lambda: uuid4().hex, clock)
        return DelegationJournal(
            admission=DelegationAdmissionWriter(
                database, current, owner_records, writes, attempts
            ),
            records=DelegationAttemptReader(database, rows, current),
            histories=DelegationHistoryReader(database, rows),
            owner_state=owners,
            closures=closures,
            publication=DelegationPublicationWriter(database, open_attempts, writes),
            starts=DelegationStartWriter(active, writes, clock),
            failures=DelegationFailureWriter(active, writes, tree),
            retries=DelegationRetryWriter(database, open_attempts, writes, attempts),
            session_work=SessionWorkReader(database, current),
            offers=SubagentOfferStore(
                database, current, open_attempts, owner_records, writes, clock
            ),
        )
