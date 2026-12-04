"""Verifies restart across a durable session failure and retry boundary."""

from pathlib import Path

import pytest
from harness.delegation.delegation_journal_factory import DelegationJournalFactory
from harness.delegation.session.detached_session_process_spawner import (
    DetachedSessionProcessSpawner,
)
from parallel_delegation.detached_session_fixture_factory import (
    DetachedSessionFixtureFactory,
)
from parallel_delegation.linked_process_environment import isolated_linked_processes

_REPOSITORY = Path(__file__).resolve().parents[4]

"""
solid-name: TestSessionRetryRecovery
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Verifies durable retry recovery after a failed session attempt.
"""


@pytest.mark.usefixtures(isolated_linked_processes.__name__)
class TestSessionRetryRecovery:
    def test_supervisor_recovers_attempts_failed_before_retry_was_persisted(
        self, tmp_path, monkeypatch, request
    ):
        fixture = DetachedSessionFixtureFactory().make(tmp_path, monkeypatch)
        request.addfinalizer(fixture.workers.finish)
        parent, _ = fixture.case.execution.admit()
        active = fixture.progress.wait_for_started(2)
        original = fixture.supervisor.stop()
        root = fixture.case.root
        journal = DelegationJournalFactory().make()
        attempts = journal.records.owned_by(root, parent)
        for record in attempts:
            assert journal.failures.failed(
                root, record.attempt.delegation_id, "Worker lost"
            )
        for token in active:
            fixture.workers.release(token)
        processes = DetachedSessionProcessSpawner(
            _REPOSITORY
            / "mcp-server/harness/delegation/session/session_supervisor_process.py"
        )

        processes.spawn(root, fixture.case.project.root, ["supervise"])
        fixture.supervisor.wait_for_replacement(original)
        started = fixture.progress.wait_for_started(3)

        assert started - active <= {
            record.attempt.delegation_id
            for record in journal.records.owned_by(root, parent)
            if record.attempt.generation == 2
        }
