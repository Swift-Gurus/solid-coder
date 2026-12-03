"""Verifies slot replenishment after the requesting MCP server exits."""

import sys
from pathlib import Path
from time import time

import pytest
from harness.delegation.delegation_database import DelegationDatabase
from harness.delegation.session.session_lease_store import SessionLeaseStore
from parallel_delegation.detached_session_fixture import DetachedSessionFixture

_REPOSITORY = Path(__file__).resolve().parents[4]
sys.path.insert(
    0, str(_REPOSITORY / "testSupport" / "integration-tests" / "hooks" / "stop")
)
from stop_process_client import StopProcessClient

"""
solid-name: TestDetachedSessionSupervisor
solid-category: integration-test
solid-spec: [SPEC-080]
solid-description: Verifies the real supervisor launches configured workflow workers and replenishes slots after MCP exit.
"""


class TestDetachedSessionSupervisor:
    @pytest.fixture(autouse=True)
    def isolate_worker_environment(self, tmp_path, monkeypatch):
        monkeypatch.setenv("HOME", str(tmp_path / "home"))
        monkeypatch.delenv("CLAUDE_PROJECT_DIR", raising=False)
        monkeypatch.delenv("CLAUDE_CODE_SESSION_ID", raising=False)

    def test_third_session_starts_after_release_without_another_mcp_request(
        self, tmp_path, monkeypatch, request
    ):
        fixture = DetachedSessionFixture(tmp_path, monkeypatch)
        request.addfinalizer(fixture.finish)
        parent, subagents = fixture.case.admit()

        first = fixture.wait_for_started(2)
        fixture.release(next(iter(first)))
        after_release = fixture.wait_for_started(3)

        assert subagents == []
        assert len(first) == 2
        assert len(after_release - first) == 1
        assert not any(
            event["event"] == "run_completed"
            for event in fixture.case.events(fixture.case.parent_dir(parent))
        )

    def test_supervisor_restart_preserves_running_leases_and_replenishes_a_slot(
        self, tmp_path, monkeypatch, request
    ):
        fixture = DetachedSessionFixture(tmp_path, monkeypatch)
        request.addfinalizer(fixture.finish)
        parent, _ = fixture.case.admit()
        first = fixture.wait_for_started(2)

        original = fixture.stop_supervisor()
        fixture.case.parent.call("flow_next", {"run_id": parent})
        fixture.wait_for_replacement(original)
        fixture.release(next(iter(first)))
        restarted = fixture.wait_for_started(3)

        assert first < restarted
        leases = SessionLeaseStore(DelegationDatabase(), time, 10)
        assert all(
            leases.latest(fixture.case.root, token).delivery == 1 for token in restarted
        )

    def test_committed_child_is_accepted_when_backend_loses_final_response(
        self, tmp_path, monkeypatch, request
    ):
        fixture = DetachedSessionFixture(tmp_path, monkeypatch)
        request.addfinalizer(fixture.finish)
        parent, _ = fixture.case.admit()
        token = next(iter(fixture.wait_for_started(2)))
        (fixture.control / f"{token}.lose-receipt").touch()

        fixture.release(token)
        fixture.wait_for_finished(token)
        fixture.wait_for_started(3)
        fixture.case.parent.call("flow_next", {"run_id": parent})

        accepted = [
            event
            for event in fixture.case.events(fixture.case.parent_dir(parent))
            if event["event"] == "delegation_accepted"
            and event["delegation_id"] == token
        ]
        assert len(accepted) == 1
        leases = SessionLeaseStore(DelegationDatabase(), time, 10)
        assert leases.latest(fixture.case.root, token).delivery == 1

    def test_coordinator_parks_and_reacquires_capacity_with_a_single_slot(
        self, tmp_path, monkeypatch, request
    ):
        fixture = DetachedSessionFixture(tmp_path, monkeypatch, limit=1, nested=True)
        request.addfinalizer(fixture.finish)
        parent = fixture.start_outer()
        started = fixture.wait_for_started(2)
        admission = next(
            event
            for event in fixture.case.events(fixture.case.parent_dir(parent))
            if event["event"] == "delegation_admitted"
        )
        coordinator = admission["delegation_id"]
        leases = SessionLeaseStore(DelegationDatabase(), time, 10)
        parked = leases.latest(fixture.case.root, coordinator)

        fixture.finish()
        fixture.wait_for_finished(coordinator)

        assert coordinator in started
        assert parked.phase == "parked"
        assert leases.latest(fixture.case.root, coordinator).delivery == 1

    def test_configured_session_presents_concurrent_grandchild_offers_and_keeps_both_owners(
        self, tmp_path, monkeypatch, request
    ):
        fixture = DetachedSessionFixture(
            tmp_path, monkeypatch, limit=2, nested=True, native_inner=True
        )
        request.addfinalizer(fixture.finish)
        parent = fixture.start_outer()
        launched = fixture.wait_for_started(3)
        admitted = next(
            event
            for event in fixture.case.events(fixture.case.parent_dir(parent))
            if event["event"] == "delegation_admitted"
        )
        coordinator = admitted["delegation_id"]
        ready = fixture.case.parent.call("flow_next", {"run_id": parent})
        independent = ready["steps"][0]
        waiting = fixture.case.parent.call(
            "flow_next",
            {
                "run_id": parent,
                "outputs": {independent["instance_id"]: {"heading": "Outer"}},
            },
        )
        stop = StopProcessClient(fixture.case.project.root, _REPOSITORY)

        assert len(launched - {coordinator}) == 2
        assert independent["step_id"] == "outer_summary"
        assert waiting["status"] == "waiting"
        assert stop.stop(parent).get("decision") == "block"
        assert stop.stop(admitted["child_run_id"]).get("decision") == "block"
        fixture.finish()
        fixture.wait_for_finished(coordinator)
        finished = fixture.case.parent.call("flow_next", {"run_id": parent})
        assert [step["step_id"] for step in finished["steps"]] == ["finalize"]
