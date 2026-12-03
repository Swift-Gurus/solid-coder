"""Exercises SPEC-080 through registered MCP tools and persisted runs."""

import json
import math
import sys
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest
from parallel_delegation.child_workflow import DelegationChildWorkflow
from parallel_delegation.controlled_session_worker import (
    ControlledDelegationSessionWorker,
)
from parallel_delegation.mcp_endpoint import DelegationMcpEndpoint
from parallel_delegation.project_fixture import DelegationProjectFixture
from parallel_delegation.review_script import DelegationReviewScript
from parallel_delegation.run_audit import DelegationRunAudit

_REPOSITORY = Path(__file__).resolve().parents[4]
sys.path.insert(
    0, str(_REPOSITORY / "testSupport" / "integration-tests" / "hooks" / "stop")
)
from stop_process_client import StopProcessClient


class TestParallelWorkflowDelegation:
    @pytest.fixture(autouse=True)
    def setup(self, tmp_path, monkeypatch):
        monkeypatch.setenv("HOME", str(tmp_path / "home"))
        self.root = tmp_path
        self.script = DelegationReviewScript()

    def test_inline_control_publishes_ordered_typed_envelopes(self):
        project = DelegationProjectFixture(self.root / "inline", None)
        results = self._inline_results(project)
        assert [entry["item"] for entry in results] == project.units
        assert len({entry["instance_id"] for entry in results}) == len(project.units)
        assert [entry["outputs"] for entry in results] == [
            {"finding": f"{unit['symbol']} finding", "accepted": True}
            for unit in project.units
        ]

    def test_subagents_claim_typed_work_and_join_results_in_inline_order(self):
        project = DelegationProjectFixture(self.root / "subagent", "subagent")
        parent = DelegationMcpEndpoint(project.root, "parent")
        prepared = self.script.preparation(parent)
        parent_id = prepared["run_id"]
        ready = self._dispatch(parent, prepared, project)
        calls = self._subagent_calls(ready, len(project.units))

        audit = DelegationRunAudit(project, parent_id)
        parent_events = json.dumps(audit.parent_events())
        children = []
        for index, call in enumerate(calls):
            delegation_id = call["arguments"]["delegation_id"]
            assert delegation_id in parent_events
            endpoint = DelegationMcpEndpoint(project.root, f"subagent-{index}")
            started = endpoint.call(call["tool"], call["arguments"])
            children.append(DelegationChildWorkflow(endpoint, call, started))
        audit.assert_bound_work(children)

        replayed = DelegationMcpEndpoint(project.root, "subagent-0")
        assert (
            replayed.call(calls[0]["tool"], calls[0]["arguments"])["run_id"]
            == children[0].run_id
        )
        waiting = self._submit_summary_heading(parent, parent_id, ready)
        self._assert_waiting(waiting, len(children))
        self._assert_poll_preserves_turn(parent, parent_id, len(children), audit)
        stop = StopProcessClient(project.root, _REPOSITORY)
        assert stop.stop(parent_id).get("decision") == "block"
        assert stop.stop(children[0].run_id).get("decision") == "block"

        by_symbol = {
            self.script.submission(child.started["steps"][0])["finding"]: child
            for child in children
        }
        source_order = [
            by_symbol[f"{unit['symbol']} finding"] for unit in project.units
        ]
        for outstanding, child in enumerate(source_order[:0:-1], start=1):
            child.finish(self.script)
            self._assert_waiting(parent.next(parent_id), len(children) - outstanding)
        source_order[0].finish(self.script)

        recovered = DelegationMcpEndpoint(project.root, "parent")
        joined = recovered.next(parent_id)
        expected = self._inline_results(
            DelegationProjectFixture(self.root / "inline-parity", None)
        )
        self._assert_parity(joined, expected)
        self._assert_parity(recovered.next(parent_id), expected)
        self._finish_parent(recovered, parent_id, joined)
        assert stop.stop(parent_id).get("decision") != "block"
        audit.assert_completion(children)

    @pytest.mark.parametrize("batch", [False, True], ids=["short", "batch"])
    def test_parallel_group_blocks_terminal_transition_without_a_consumer(self, batch):
        project = DelegationProjectFixture(
            self.root / "group", "subagent", parallel_group=True, batch=batch
        )
        parent = DelegationMcpEndpoint(project.root, "parent")
        prepared = self.script.preparation(parent)
        parent_id = prepared["run_id"]
        ready = self._dispatch(parent, prepared, project)
        calls = self._subagent_calls(ready, len(project.units))
        self._assert_waiting(
            self._submit_summary_heading(parent, parent_id, ready), len(calls)
        )
        stop = StopProcessClient(project.root, _REPOSITORY)
        assert stop.stop(parent_id).get("decision") == "block"
        for call in calls:
            endpoint = DelegationMcpEndpoint(
                project.root, call["arguments"]["delegation_id"]
            )
            started = endpoint.call(call["tool"], call["arguments"])
            DelegationChildWorkflow(endpoint, call, started).finish(self.script)
        assert parent.next(parent_id)["status"] == "done"
        assert stop.stop(parent_id).get("decision") != "block"

    def test_reentrant_main_session_stop_keeps_outstanding_children(self):
        project = DelegationProjectFixture(self.root / "main-stop", "subagent")
        parent = DelegationMcpEndpoint(project.root, "parent-stop")
        prepared = parent.call("flow_start", {"flow": "acceptance-review-parent"})
        ready = parent.next(
            None, {prepared["steps"][0]["instance_id"]: project.prepared}
        )
        parent.next(
            None,
            {
                ready["steps"][0]["instance_id"]: self.script.submission(
                    ready["steps"][0]
                )
            },
        )

        stop = StopProcessClient(project.root, _REPOSITORY, "parent-stop")
        result = stop.stop(None, repeated=True)

        assert result.get("decision") == "block"

    def test_mcp_launches_sessions_without_blocking_parent_and_limits_overlap(self):
        project = DelegationProjectFixture(self.root / "sessions", "session")
        worker = ControlledDelegationSessionWorker(
            project.root, lambda child: child.finish(self.script)
        )
        parent = DelegationMcpEndpoint(project.root, "parent", worker)
        prepared = self.script.preparation(parent)
        parent_id = prepared["run_id"]

        with ThreadPoolExecutor(max_workers=1) as executor:
            try:
                dispatched = executor.submit(self._dispatch, parent, prepared, project)
                ready = dispatched.result(timeout=5)
                self._assert_independent_step(ready)
                assert not ready.get("delegations")
                first, second = [worker.arrived.get(timeout=5) for _ in range(2)]

                waiting = self._submit_summary_heading(parent, parent_id, ready)
                self._assert_waiting(waiting, len(project.units))
                self._assert_poll_preserves_turn(
                    parent,
                    parent_id,
                    len(project.units),
                    DelegationRunAudit(project, parent_id),
                )
                assert worker.finished.empty()

                worker.release(second)
                assert worker.finished.get(timeout=5) == second.delegation_id
                third = worker.arrived.get(timeout=5)
                self._assert_waiting(parent.next(parent_id), 2)
                worker.release(third)
                assert worker.finished.get(timeout=5) == third.delegation_id
                self._assert_waiting(parent.next(parent_id), 1)
                worker.release(first)
                assert worker.finished.get(timeout=5) == first.delegation_id
                joined = self._await_join(parent, parent_id)
                expected = self._inline_results(
                    DelegationProjectFixture(self.root / "inline-parity", None)
                )
                self._assert_parity(joined, expected)
                self._finish_parent(parent, parent_id, joined)
            finally:
                worker.close()

        children = [first, second, third]
        self._assert_start_calls([child.call for child in children])
        audit = DelegationRunAudit(project, parent_id)
        audit.assert_bound_work(children)
        assert worker.peak_active == 2
        assert len(set(worker.calls)) == len(worker.calls) == len(project.units)
        audit.assert_completion(children)

    @pytest.mark.parametrize("delegated", [False, True], ids=["inline", "delegated"])
    def test_catalog_expands_enabled_unit_rules_and_one_file_rule(self, delegated):
        project = DelegationProjectFixture(
            self.root / "catalog", "subagent" if delegated else None, catalog=True
        )
        parent = DelegationMcpEndpoint(project.root, "catalog")
        prepared = self.script.preparation(parent)
        ready = self._dispatch(parent, prepared, project)
        assert ready.get("error") is None, ready
        prospective_source = project.prepared["review_file"]["content"]
        if not delegated:
            prompts = [
                step["prompt"].splitlines()[0]
                for step in ready["steps"]
                if prospective_source in step["prompt"]
            ]
            assert Counter(prompts) == {
                f"Unit Alpha in {prospective_source}": 2,
                f"Unit Beta in {prospective_source}": 2,
                f"File {prospective_source}": 1,
            }
            return

        self._assert_independent_step(ready)
        calls = ready["delegations"]
        assert Counter(call["arguments"]["flow"] for call in calls) == {
            "acceptance-srp": 2,
            "acceptance-ocp": 2,
            "acceptance-file": 1,
        }
        assert len({call["arguments"]["delegation_id"] for call in calls}) == 5
        received = Counter()
        for call in calls:
            arguments = call["arguments"]
            self._assert_start_calls([call], flow=arguments["flow"])
            endpoint = DelegationMcpEndpoint(project.root, arguments["delegation_id"])
            started = endpoint.call(call["tool"], arguments)
            log = project.audit_directory(
                prepared["run_id"], arguments["delegation_id"]
            )
            params = json.loads((log / "run-metadata.json").read_text())["params"]
            ordinary = endpoint.call(
                "flow_start",
                {"flow": arguments["flow"], "isolated": True, "params": params},
            )
            assert (
                [step["step_id"] for step in started["steps"]]
                == [step["step_id"] for step in ordinary["steps"]]
                == ["measure", "classify_exception"]
            )
            prompt = started["steps"][0]["prompt"].splitlines()[0]
            received[(arguments["flow"], prompt)] += 1
        assert received == {
            ("acceptance-srp", f"Unit Alpha in {prospective_source}"): 1,
            ("acceptance-srp", f"Unit Beta in {prospective_source}"): 1,
            ("acceptance-ocp", f"Unit Alpha in {prospective_source}"): 1,
            ("acceptance-ocp", f"Unit Beta in {prospective_source}"): 1,
            ("acceptance-file", f"File {prospective_source}"): 1,
        }

    def test_session_coordinator_owns_subagents_and_both_ancestors_wait(self):
        project = DelegationProjectFixture(
            self.root / "nested", "subagent", parallel_group=True, nested=True
        )
        worker = ControlledDelegationSessionWorker(
            project.root, self._assert_finished_session
        )
        outer = DelegationMcpEndpoint(project.root, "outer", worker)
        authorized = outer.call(
            "flow_start", {"flow": "acceptance-review-outer", "isolated": True}
        )
        outer_id = authorized["run_id"]
        assert [step["step_id"] for step in authorized["steps"]] == ["authorize"]
        step = authorized["steps"][0]
        with ThreadPoolExecutor(max_workers=1) as executor:
            try:
                ready = executor.submit(
                    outer.next, outer_id, {step["instance_id"]: {"ready": True}}
                ).result(timeout=5)
                assert [step["step_id"] for step in ready["steps"]] == ["outer_summary"]
                assert not ready.get("delegations")
                coordinator = worker.arrived.get(timeout=5)
                self._assert_start_calls(
                    [coordinator.call], flow="acceptance-review-parent"
                )
                step = ready["steps"][0]
                self._assert_waiting(
                    outer.next(outer_id, {step["instance_id"]: {"heading": "Report"}}),
                    1,
                )
                launched = self._dispatch(
                    coordinator.endpoint, coordinator.started, project
                )
                calls = self._subagent_calls(launched, len(project.units))
                self._assert_waiting(
                    self._submit_summary_heading(
                        coordinator.endpoint, coordinator.run_id, launched
                    ),
                    len(calls),
                )
                stop = StopProcessClient(project.root, _REPOSITORY)
                assert stop.stop(outer_id).get("decision") == "block"
                assert stop.stop(coordinator.run_id).get("decision") == "block"

                for call in calls:
                    endpoint = DelegationMcpEndpoint(
                        project.root, call["arguments"]["delegation_id"]
                    )
                    started = endpoint.call(call["tool"], call["arguments"])
                    DelegationChildWorkflow(endpoint, call, started).finish(self.script)
                assert (
                    self._await_join(coordinator.endpoint, coordinator.run_id)["status"]
                    == "done"
                )
                worker.release(coordinator)
                assert worker.finished.get(timeout=5) == coordinator.delegation_id
                final = self._await_join(outer, outer_id)
                assert [step["step_id"] for step in final["steps"]] == ["finalize"]
                step = final["steps"][0]
                assert (
                    outer.next(outer_id, {step["instance_id"]: {"accepted": True}})[
                        "status"
                    ]
                    == "done"
                )
            finally:
                worker.close()

        coordinator_log = project.audit_directory(outer_id, coordinator.delegation_id)
        for call in calls:
            grandchild_log = (
                coordinator_log
                / "logs"
                / "delegate"
                / call["arguments"]["delegation_id"]
            )
            assert (grandchild_log / "events.jsonl").is_file()
        assert stop.stop(coordinator.run_id).get("decision") != "block"
        assert stop.stop(outer_id).get("decision") != "block"

    def _assert_finished_session(self, child):
        assert child.endpoint.status(child.run_id)["status"] == "done"

    def _dispatch(self, parent, prepared, project):
        return parent.next(
            prepared["run_id"], {prepared["steps"][0]["instance_id"]: project.prepared}
        )

    def _subagent_calls(self, ready, count):
        self._assert_independent_step(ready)
        calls = ready["delegations"]
        assert len(calls) == count
        self._assert_start_calls(calls)
        return calls

    def _assert_start_calls(self, calls, *, flow="acceptance-review-rule"):
        assert len({call["arguments"]["delegation_id"] for call in calls}) == len(calls)
        for call in calls:
            arguments = call["arguments"]
            assert call["tool"] == "flow_start"
            assert arguments["flow"] == flow
            assert arguments["isolated"] is True
            assert arguments["delegation_id"]
            assert "params" not in arguments

    def _assert_independent_step(self, ready):
        assert ready.get("error") is None, ready
        assert [step["step_id"] for step in ready["steps"]] == ["prepare_summary"]

    def _submit_summary_heading(self, parent, run_id, ready):
        step = ready["steps"][0]
        return parent.next(run_id, {step["instance_id"]: self.script.submission(step)})

    def _assert_waiting(self, response, outstanding):
        assert response.get("error") is None, response
        assert response["status"] == "waiting", response
        assert response.get("steps", []) == []
        assert response["wait"]["outstanding"] == outstanding
        interval = response["wait"]["retry_after_seconds"]
        assert math.isfinite(interval) and interval > 0

    def _assert_poll_preserves_turn(self, parent, run_id, outstanding, audit):
        before = parent.status(run_id)["turn_count"]
        attempts = audit.attempt_events()
        for _ in range(3):
            self._assert_waiting(parent.next(run_id), outstanding)
        assert parent.status(run_id)["turn_count"] == before
        assert audit.attempt_events() == attempts

    def _await_join(self, parent, run_id):
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            current = parent.next(run_id)
            assert current.get("error") is None, current
            if current["status"] != "waiting":
                return current
            time.sleep(min(current["wait"]["retry_after_seconds"], 0.05))
        pytest.fail("The parent did not reconcile the completed child runs")

    def _assert_parity(self, joined, expected):
        assert joined.get("error") is None, joined
        assert [step["step_id"] for step in joined["steps"]] == ["summarize"]
        rendered = self.script.prompt_value(
            joined["steps"][0]["prompt"], "Published results"
        )
        assert rendered == expected

    def _finish_parent(self, parent, run_id, joined):
        step = joined["steps"][0]
        finished = parent.next(
            run_id, {step["instance_id"]: self.script.submission(step)}
        )
        assert finished["status"] == "done", finished

    def _inline_results(self, project: DelegationProjectFixture) -> list:
        endpoint = DelegationMcpEndpoint(project.root, "inline")
        started = self.script.preparation(endpoint)
        run_id = started["run_id"]
        current = endpoint.next(
            run_id, {started["steps"][0]["instance_id"]: project.prepared}
        )
        results = None
        for _ in range(12):
            assert current.get("error") is None, current
            if current["status"] == "done":
                break
            outputs = {}
            for step in current["steps"]:
                prompt = step["prompt"]
                if prompt.startswith("Published results"):
                    results = self.script.prompt_value(prompt, "Published results")
                outputs[step["instance_id"]] = self.script.submission(step)
            assert outputs, current
            current = endpoint.next(run_id, outputs)
        assert current["status"] == "done", current
        assert results is not None
        return results
