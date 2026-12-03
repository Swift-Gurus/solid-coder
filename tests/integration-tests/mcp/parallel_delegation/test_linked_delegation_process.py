"""Verifies the durable linked-child protocol across production MCP processes."""

import json
from concurrent.futures import ThreadPoolExecutor

import pytest
from harness.delegation.delegation_journal_factory import DelegationJournalFactory
from parallel_delegation.linked_delegation_case import LinkedDelegationCase
from parallel_delegation.linked_flow_process import LinkedFlowProcess

"""
solid-name: TestLinkedDelegationProcess
solid-category: integration-test
solid-spec: [SPEC-080]
solid-description: Verifies process-independent claim identity, typed provisioning, and project-local isolation.
"""


class TestLinkedDelegationProcess:
    @pytest.fixture(autouse=True)
    def isolate_host_context(self, tmp_path, monkeypatch):
        monkeypatch.setenv("HOME", str(tmp_path / "home"))
        monkeypatch.delenv("CLAUDE_PROJECT_DIR", raising=False)
        monkeypatch.delenv("CLAUDE_CODE_SESSION_ID", raising=False)

    @pytest.mark.parametrize(
        ("worker_setting", "expected_mode", "offer_count"),
        [(None, "session", 0), ("session", "session", 0), ("subagent", "subagent", 3)],
    )
    def test_parallel_group_admits_the_configured_project_worker_mode(
        self, tmp_path, worker_setting, expected_mode, offer_count
    ):
        case = LinkedDelegationCase(
            tmp_path / "project",
            isolated=True,
            selector=None,
            parallel_group=True,
            worker_setting=worker_setting,
        )

        parent_id, offers = case.admit()

        assert len(offers) == offer_count
        assert [
            event["worker_mode"]
            for event in case.events(case.parent_dir(parent_id))
            if event["event"] == "delegation_admitted"
        ] == [expected_mode] * 3

    @pytest.mark.parametrize("isolated", [False, True], ids=["main", "isolated"])
    def test_concurrent_redelivery_after_admission_reopens_one_child(
        self, tmp_path, isolated
    ):
        case = LinkedDelegationCase(tmp_path / "project", isolated=isolated)
        parent_id, offers = case.admit()
        first = LinkedFlowProcess(case.project.root, "worker-one")
        duplicate = LinkedFlowProcess(case.project.root, "worker-two")

        with ThreadPoolExecutor(max_workers=2) as workers:
            start = workers.submit(first.call, "flow_start", offers[0])
            replay = workers.submit(duplicate.call, "flow_start", offers[0])
            child = start.result()
            duplicate_child = replay.result()
        next_step = first.call(
            "flow_next",
            {
                "run_id": child["run_id"],
                "outputs": {child["steps"][0]["instance_id"]: {"finding": "observed"}},
            },
        )

        assert child["run_id"] == duplicate_child["run_id"]
        assert [step["step_id"] for step in next_step["steps"]] == ["publish"]
        assert (
            case.project.prepared["review_file"]["content"]
            in child["steps"][0]["prompt"]
        )
        directory = (
            case.parent_dir(parent_id) / "logs/delegate" / offers[0]["delegation_id"]
        )
        metadata = json.loads((directory / "run-metadata.json").read_text())
        assert metadata["params"]["review_file"] == case.project.prepared["review_file"]
        assert [
            event["run_id"]
            for event in case.events(directory)
            if event["event"] == "run_started"
        ] == [child["run_id"]]
        assert [
            event["step_id"]
            for event in case.events(case.parent_dir(parent_id))
            if event["event"] == "step_completed"
        ] == ["prepare"]
        assert {
            path.name
            for path in (case.parent_dir(parent_id) / "logs/delegate").iterdir()
        } == {offer["delegation_id"] for offer in offers}

    def test_failed_queued_attempt_replays_audit_and_fences_its_old_token(
        self, tmp_path
    ):
        case = LinkedDelegationCase(tmp_path / "project", isolated=True)
        parent_id, offers = case.admit()
        old = offers[0]
        journal = DelegationJournalFactory().make()
        token = old["delegation_id"]
        reason = "worker unavailable before start"
        assert journal.failed(case.root, token, reason)
        renewed = journal.retry(case.root, token)
        assert renewed is not None

        case.parent.call("flow_next", {"run_id": parent_id})
        worker = LinkedFlowProcess(case.project.root, "retry-worker")
        rejected = worker.exchange("flow_start", old)
        accepted = worker.call(
            "flow_start", {**old, "delegation_id": renewed.attempt.delegation_id}
        )

        assert rejected["result"]["isError"]
        assert renewed.assignment.assignment_id == token
        events = case.events(case.parent_dir(parent_id))
        assert [
            event["reason"] for event in events if event["event"] == "delegation_failed"
        ] == [reason]
        retry_log = (
            case.parent_dir(parent_id)
            / "logs/delegate"
            / token
            / "attempts"
            / renewed.attempt.delegation_id
        )
        assert (retry_log / "workflow.yaml").exists()
        assert accepted["run_id"] == renewed.attempt.child_run_id

    def test_restart_reconciles_each_terminal_child_only_once(self, tmp_path):
        case = LinkedDelegationCase(tmp_path / "project", isolated=True)
        parent, offers = case.admit()
        case.acknowledge(parent)
        for offer in reversed(offers):
            case.complete_child(offer)

        first = case.parent.call("flow_next", {"run_id": parent})
        repeated = case.parent.call("flow_next", {"run_id": parent})

        assert first["steps"] == repeated["steps"]
        assert [step["step_id"] for step in first["steps"]] == ["summarize"]
        published = [
            event
            for event in case.events(case.parent_dir(parent))
            if event["event"] == "delegation_accepted"
        ]
        assert len(published) == len(offers)
        assert len({event["assignment_id"] for event in published}) == len(offers)

    def test_rejected_terminal_output_retries_only_the_failed_assignment(
        self, tmp_path
    ):
        case = LinkedDelegationCase(tmp_path / "project", isolated=True)
        parent, offers = case.admit()
        case.acknowledge(parent)
        case.complete_child(offers[0])
        first = case.parent.call("flow_next", {"run_id": parent})
        case.change_child_output_contract()
        case.complete_child(offers[1])

        retried = case.parent.call("flow_next", {"run_id": parent})
        events = case.events(case.parent_dir(parent))

        assert first["wait"]["outstanding"] == 2
        assert retried["wait"]["outstanding"] == 2
        assert [
            event["delegation_id"]
            for event in events
            if event["event"] == "delegation_accepted"
        ] == [offers[0]["delegation_id"]]
        assert [
            event["assignment_id"]
            for event in events
            if event["event"] == "delegation_admitted" and event["attempt"] == 2
        ] == [offers[1]["delegation_id"]]

    def test_exhausted_child_keeps_parent_waiting_until_siblings_settle(self, tmp_path):
        case = LinkedDelegationCase(tmp_path / "project", isolated=True)
        parent, offers = case.admit()
        case.acknowledge(parent)
        reason = "Worker launch failed before claim"

        waiting = case.exhaust(parent, offers[0], reason=reason)
        case.complete_child(offers[1])
        still_waiting = case.parent.call("flow_next", {"run_id": parent})
        case.complete_child(offers[2])
        finished = case.parent.call("flow_next", {"run_id": parent})
        reopened = case.parent.call("flow_next", {"run_id": parent})

        assert waiting["wait"]["outstanding"] == 2
        assert still_waiting["wait"]["outstanding"] == 1
        assert finished["status"] == "failed"
        assert finished["steps"] == []
        assert reason in finished["error"]
        assert reopened == finished

    def test_conflicting_claims_leave_the_issued_assignment_available(self, tmp_path):
        case = LinkedDelegationCase(tmp_path / "project", isolated=True)
        wrong_project = tmp_path / "other"
        case.configure(wrong_project)
        _, offers = case.admit()
        offer = offers[0]
        worker = LinkedFlowProcess(case.project.root, "worker")
        outsider = LinkedFlowProcess(wrong_project, "wrong-project")

        bad_workflow = worker.exchange("flow_start", {**offer, "flow": "another"})
        bad_parent = worker.exchange(
            "flow_start", {**offer, "parent_run_id": "another"}
        )
        bad_project = outsider.exchange("flow_start", offer)
        child = worker.call("flow_start", offer)

        assert bad_workflow["result"]["isError"]
        assert bad_parent["result"]["isError"]
        assert bad_project["result"]["isError"]
        assert [step["step_id"] for step in child["steps"]] == ["inspect"]
