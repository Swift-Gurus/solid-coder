import pytest
from harness.delegation.delegation_database import DelegationDatabase
from harness.delegation.delegation_driver_store_factory import (
    DelegationDriverStoreFactory,
)
from harness.delegation.delegation_journal_factory import DelegationJournalFactory
from harness.run.event_appender import EventAppender, EventSerializer, POSIXFileAppender
from harness.run.runs_base_dir_resolver import RunsBaseDirResolver
from harness.session.static_session_id_reader import StaticSessionIdReader
from parallel_delegation.linked_delegation_case_factory import (
    LinkedDelegationCaseFactory,
)

"""
solid-name: TestDelegationDriverRetirement
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Verifies that retiring an isolated owner preserves other driven work.
"""


@pytest.mark.usefixtures("isolated_delegation_home")
class TestDelegationDriverRetirement:
    def test_retirement_is_scoped_to_the_terminal_owner(self, tmp_path):
        case = LinkedDelegationCaseFactory().make(tmp_path / "project", isolated=True)
        finished, _ = case.execution.admit()
        pending, pending_offers = case.execution.admit()
        owners = RunsBaseDirResolver(lambda: case.root.parent)
        database = DelegationDatabase()
        factory = DelegationDriverStoreFactory()
        first = factory.make(owners, StaticSessionIdReader("first"))
        second = factory.make(owners, StaticSessionIdReader("second"))
        journal = DelegationJournalFactory().make()
        first.record(finished)
        first.record(pending)
        second.record(finished)
        for offer in pending_offers:
            assert journal.failures.failed(case.root, offer["delegation_id"], "retry")
        for record in journal.records.owned_by(case.root, finished):
            attempt = record.attempt
            assert journal.starts.started(case.root, attempt.delegation_id)
            assert journal.publication.accept(
                case.root, attempt.delegation_id, attempt.child_run_id, None
            )
        EventAppender(EventSerializer(), POSIXFileAppender()).append(
            str(case.locations.parent_dir(finished) / "events.jsonl"),
            "run_completed",
            {"run_id": finished},
        )

        assert first.read() == [pending]
        first.retire(finished)
        second.record(finished)
        first.retire(pending)

        assert first.read() == [pending]
        assert second.read() == []
        with database.open(case.root) as connection:
            assert (
                connection.execute(
                    "SELECT session_id FROM delegation_drivers WHERE owner_id = ?",
                    (finished,),
                ).fetchall()
                == []
            )
