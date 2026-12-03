"""Exercises discovery and fanout of two new workflows through registered MCP tools."""

import json
from concurrent.futures import ThreadPoolExecutor

import pytest
from parallel_delegation.child_workflow import DelegationChildWorkflow
from parallel_delegation.controlled_session_worker import (
    ControlledDelegationSessionWorker,
)
from parallel_delegation.generic_batch_fixture import GenericDelegationBatchFixture
from parallel_delegation.mcp_endpoint import DelegationMcpEndpoint


class TestGenericWorkflowDelegation:
    @pytest.mark.parametrize("mode", ["inline", "session", "subagent"])
    def test_new_workflows_with_distinct_outputs_can_share_a_group(
        self, tmp_path, monkeypatch, request, mode
    ):
        monkeypatch.setenv("HOME", str(tmp_path / "home"))
        batch = GenericDelegationBatchFixture(tmp_path, mode=mode)
        worker = ControlledDelegationSessionWorker(batch.project, batch.finish_child)
        request.addfinalizer(worker.close)
        parent = DelegationMcpEndpoint(batch.project, "invoice-batch", worker)
        started = parent.call("flow_start", {"flow": "invoice-batch", "isolated": True})
        assert [step["step_id"] for step in started["steps"]] == ["prepare_batch"]
        run_id = started["run_id"]
        if mode == "inline":
            self._assert_inline_batch(parent, run_id, started, batch)
            assert worker.calls == []
            return

        if mode == "subagent":
            ready = parent.next(run_id, batch.submissions(started))
            self._assert_acknowledgement(ready)
            children = self._start_subagents(batch, ready)
            self._assert_children(batch, run_id, children)
            self._drive_join(parent, run_id, ready, batch, children, batch.finish_child)
            assert worker.calls == []
            self._assert_child_outputs(batch, run_id, children)
            return

        with ThreadPoolExecutor(max_workers=1) as executor:
            try:
                ready = executor.submit(
                    parent.next, run_id, batch.submissions(started)
                ).result(timeout=5)
                self._assert_acknowledgement(ready)
                assert not ready.get("delegations")
                children = {
                    child.call["arguments"]["flow"]: child
                    for child in (worker.arrived.get(timeout=5) for _ in range(2))
                }
                self._assert_children(batch, run_id, children)

                def complete_session(child):
                    worker.release(child)
                    assert worker.finished.get(timeout=5) == child.delegation_id

                self._drive_join(
                    parent, run_id, ready, batch, children, complete_session
                )
            finally:
                worker.close()

        assert worker.peak_active == 2
        assert len(worker.calls) == 2
        self._assert_child_outputs(batch, run_id, children)

    def _start_subagents(self, batch, ready):
        calls = ready["delegations"]
        assert len(calls) == 2
        assert {call["arguments"]["flow"] for call in calls} == {
            "invoice-total",
            "delivery-plan",
        }
        children = {}
        for call in calls:
            arguments = call["arguments"]
            assert call["tool"] == "flow_start"
            assert arguments["isolated"] is True
            assert arguments["delegation_id"]
            assert "params" not in arguments
            endpoint = DelegationMcpEndpoint(batch.project, arguments["delegation_id"])
            child = endpoint.call(call["tool"], arguments)
            children[arguments["flow"]] = DelegationChildWorkflow(endpoint, call, child)
        return children

    def _assert_acknowledgement(self, ready):
        assert ready.get("error") is None, ready
        assert [step["step_id"] for step in ready["steps"]] == ["acknowledge_batch"]

    def _assert_children(self, batch, run_id, children):
        assert set(children) == {"invoice-total", "delivery-plan"}
        assert len({child.run_id for child in children.values()}) == 2
        assert len({child.delegation_id for child in children.values()}) == 2
        self._assert_typed_child_inputs(batch, run_id, children)

    def _drive_join(self, parent, run_id, ready, batch, children, finish):
        self._assert_waiting(
            parent.next(run_id, batch.submissions(ready)), outstanding=2
        )
        finish(children["delivery-plan"])
        self._assert_waiting(parent.next(run_id), outstanding=1)
        finish(children["invoice-total"])
        self._assert_finalization(parent, run_id, parent.next(run_id), batch)

    def _assert_inline_batch(self, parent, run_id, started, batch):
        ready = parent.next(run_id, batch.submissions(started))
        executed = {"prepare_batch"}
        for _ in range(5):
            assert ready.get("error") is None, ready
            if ready["status"] == "done":
                break
            assert ready["steps"], ready
            executed.update(
                step["step_id"].rsplit(".", 1)[-1] for step in ready["steps"]
            )
            ready = parent.next(run_id, batch.submissions(ready))
        assert ready["status"] == "done", ready
        assert executed == batch.outputs.keys()

    def _assert_typed_child_inputs(self, batch, run_id, children):
        prepared = batch.outputs["prepare_batch"]
        bindings = {
            "invoice-total": {"purchase": prepared["purchase"]},
            "delivery-plan": {"destinations": prepared["destinations"]},
        }
        for flow, child in children.items():
            assert child.call["tool"] == "flow_start"
            assert child.call["arguments"]["isolated"] is True
            assert "params" not in child.call["arguments"]
            child_log = batch.runs / run_id / "logs" / "delegate" / child.delegation_id
            bound = json.loads((child_log / "run-metadata.json").read_text())["params"]
            assert json.dumps(bound, sort_keys=True) == json.dumps(
                bindings[flow], sort_keys=True
            )

    def _assert_child_outputs(self, batch, run_id, children):
        output_steps = {
            "invoice-total": "calculate_amount",
            "delivery-plan": "build_routes",
        }
        for flow, child in children.items():
            log = batch.runs / run_id / "logs" / "delegate" / child.delegation_id
            events = [
                json.loads(line)
                for line in (log / "events.jsonl").read_text().splitlines()
            ]
            step_id = output_steps[flow]
            assert [
                event["outputs"]
                for event in events
                if event["event"] == "step_completed" and event["step_id"] == step_id
            ] == [batch.outputs[step_id]]

    def _assert_waiting(self, response, outstanding):
        assert response.get("error") is None, response
        assert response["status"] == "waiting", response
        assert response.get("steps", []) == []
        assert response["wait"]["outstanding"] == outstanding

    def _assert_finalization(self, parent, run_id, response, batch):
        assert response.get("error") is None, response
        assert [step["step_id"] for step in response["steps"]] == ["close_batch"]
        committed = [
            json.loads(line)
            for line in (batch.runs / run_id / "events.jsonl").read_text().splitlines()
        ]
        assert {
            event["flow"]: event["result"]["outputs"]
            for event in committed
            if event["event"] == "delegation_accepted"
        } == {
            "invoice-total": batch.outputs["calculate_amount"],
            "delivery-plan": batch.outputs["build_routes"],
        }
        assert parent.next(run_id, batch.submissions(response))["status"] == "done"
