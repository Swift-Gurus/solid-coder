"""Exercises native subagent capability and offer fencing through production MCP."""

import pytest
from parallel_delegation.linked_delegation_case import LinkedDelegationCase
from parallel_delegation.linked_flow_process import LinkedFlowProcess

"""
solid-name: TestNativeSubagentOffers
solid-category: integration-test
solid-spec: [SPEC-080]
solid-description: Verifies bounded driver offers, unavailable native hosts, and generation-correlated launch feedback.
"""


class TestNativeSubagentOffers:
    @pytest.fixture(autouse=True)
    def isolate(self, tmp_path, monkeypatch):
        monkeypatch.setenv("HOME", str(tmp_path / "home"))
        monkeypatch.delenv("CLAUDE_PROJECT_DIR", raising=False)
        monkeypatch.delenv("CLAUDE_CODE_SESSION_ID", raising=False)

    def test_capacity_one_reoffers_same_token_and_releases_slot_after_completion(
        self, tmp_path
    ):
        case = LinkedDelegationCase(
            tmp_path / "project",
            isolated=True,
            host={"native_subagents": True, "max_subagents": 1},
        )
        parent, first = case.admit()
        ack = case.acknowledge(parent)
        worker = LinkedFlowProcess(case.project.root, "native-child")
        worker.call("flow_start", first[0])

        held = case.parent.call("flow_next", {"run_id": parent})
        case.complete_child(first[0])
        released = case.parent.call("flow_next", {"run_id": parent})

        assert len(first) == 1
        assert [entry["arguments"] for entry in ack["delegations"]] == first
        assert held.get("delegations", []) == []
        assert len(released["delegations"]) == 1
        assert released["delegations"][0]["arguments"] != first[0]

    def test_explicitly_unavailable_host_records_launch_failure_before_claim(
        self, tmp_path
    ):
        case = LinkedDelegationCase(
            tmp_path / "project", isolated=True, host={"native_subagents": False}
        )

        parent, offers = case.admit()

        assert offers == []
        failures = [
            event
            for event in case.events(case.parent_dir(parent))
            if event["event"] == "delegation_failed"
        ]
        assert len(failures) == 3
        assert all("native subagent" in event["reason"] for event in failures)

    def test_driver_launch_failure_retries_only_the_reported_offer(self, tmp_path):
        case = LinkedDelegationCase(tmp_path / "project", isolated=True)
        parent, offered = case.admit()
        reason = "Native launch refused the assigned subagent"

        response = case.parent.call(
            "flow_next",
            {
                "run_id": parent,
                "delegation_failures": [
                    {"delegation_id": offered[0]["delegation_id"], "reason": reason}
                ],
            },
        )

        assert [step["step_id"] for step in response["steps"]] == ["prepare_summary"]
        events = case.events(case.parent_dir(parent))
        assert [
            event["reason"] for event in events if event["event"] == "delegation_failed"
        ] == [reason]
        assert [
            event["assignment_id"]
            for event in events
            if event["event"] == "delegation_admitted" and event["attempt"] == 2
        ] == [offered[0]["delegation_id"]]
