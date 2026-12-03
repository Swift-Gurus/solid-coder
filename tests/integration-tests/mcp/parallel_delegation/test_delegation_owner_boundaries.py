"""Verifies delegation boundaries through registered MCP and Stop calls."""

import sys
from pathlib import Path

import pytest
import yaml
from parallel_delegation.child_workflow import DelegationChildWorkflow
from parallel_delegation.generic_batch_fixture import GenericDelegationBatchFixture
from parallel_delegation.mcp_endpoint import DelegationMcpEndpoint

_REPOSITORY = Path(__file__).resolve().parents[4]
sys.path.insert(
    0, str(_REPOSITORY / "testSupport" / "integration-tests" / "hooks" / "stop")
)
from stop_process_client import StopProcessClient

"""
solid-name: TestDelegationOwnerBoundaries
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Verifies the boundaries of nested and isolated delegation ownership.
"""


class TestDelegationOwnerBoundaries:
    @pytest.fixture(autouse=True)
    def prepare(self, tmp_path, monkeypatch):
        monkeypatch.setenv("HOME", str(tmp_path / "home"))
        self.batch = GenericDelegationBatchFixture(tmp_path, mode="subagent")
        self.parent = DelegationMcpEndpoint(tmp_path, "native-parent")
        self.parent_yaml = tmp_path / "workflows" / "parent" / "workflow.yaml"

    def test_delegated_child_of_inline_wrapper_keeps_its_owner(self):
        parent = yaml.safe_load(self.parent_yaml.read_text())
        invoice = parent["steps"][1]["steps"][0]
        parent["steps"][1] = {
            **{key: invoice[key] for key in ("depends_on", "with")},
            "include": {"workflow": "wrapper"},
            "as": "process_batch",
        }
        self.parent_yaml.write_text(yaml.safe_dump(parent))
        wrapper = self.parent_yaml.parents[1] / "wrapper" / "workflow.yaml"
        wrapper.parent.mkdir()
        wrapper.write_text(
            yaml.safe_dump(
                {
                    "id": "wrapper",
                    "name": "Wrapper",
                    "max_turns": 8,
                    "steps": [
                        {
                            "include": {"workflow": "invoice-total"},
                            "as": "total",
                            "delegate": "subagent",
                            "with": {"purchase": "{{params.purchase}}"},
                        }
                    ],
                }
            )
        )

        run_id, ready = self._submit_preparation()
        [call] = ready.get("delegations", [])
        assert call["arguments"]["flow"] == "invoice-total"
        waiting = self.parent.next(run_id, self.batch.submissions(ready))
        assert waiting["wait"]["outstanding"] == 1
        worker = DelegationMcpEndpoint(self.batch.project, "invoice-worker")
        child = worker.call(call["tool"], call["arguments"])
        self.batch.finish_child(DelegationChildWorkflow(worker, call, child))

        joined = self.parent.next(run_id)
        assert [step["step_id"] for step in joined["steps"]] == ["close_batch"]
        assert (
            self.parent.next(run_id, self.batch.submissions(joined))["status"] == "done"
        )

    @pytest.mark.parametrize(
        "step_count", (2, 4), ids=("without-consumer", "with-consumer")
    )
    def test_final_model_turn_prevents_new_admissions(self, step_count):
        parent = yaml.safe_load(self.parent_yaml.read_text())
        parent["max_turns"] = 1
        parent["steps"] = parent["steps"][:step_count]
        self.parent_yaml.write_text(yaml.safe_dump(parent))

        run_id, closed = self._submit_preparation()

        assert closed["status"] == "timed_out"
        assert not closed.get("delegations")
        assert not (self.batch.runs / run_id / "logs" / "delegate").exists()

    def test_stop_without_run_id_checks_only_the_driving_session(self):
        _, ready = self._submit_preparation()
        assert len(ready["delegations"]) == 2
        driver = StopProcessClient(self.batch.project, _REPOSITORY, "native-parent")
        unrelated = StopProcessClient(self.batch.project, _REPOSITORY, "unrelated")

        assert driver.stop(None).get("decision") == "block"
        assert driver.stop(None, repeated=True).get("decision") == "block"
        assert unrelated.stop(None) == {}

    def _submit_preparation(self):
        started = self.parent.call(
            "flow_start", {"flow": "invoice-batch", "isolated": True}
        )
        run_id = started["run_id"]
        return run_id, self.parent.next(run_id, self.batch.submissions(started))
