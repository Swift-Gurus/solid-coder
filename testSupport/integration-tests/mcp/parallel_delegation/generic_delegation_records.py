"""Checks child results and terminal workflow evidence in persisted logs."""

from collections.abc import Callable
from pathlib import Path

"""
solid-name: GenericDelegationRecords
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Verifies child outputs and finalization evidence for a generic delegation batch.
"""


class GenericDelegationRecords:
    def __init__(self, read_events: Callable[[Path], list[dict]]) -> None:
        self.read_events = read_events

    def assert_child_outputs(self, batch, run_id, children):
        output_steps = {
            "invoice-total": "calculate_amount",
            "delivery-plan": "build_routes",
        }
        for flow, child in children.items():
            log = batch.runs / run_id / "logs" / "delegate" / child.delegation_id
            events = self.read_events(log / "events.jsonl")
            step_id = output_steps[flow]
            assert [
                event["outputs"]
                for event in events
                if event["event"] == "step_completed" and event["step_id"] == step_id
            ] == [batch.outputs[step_id]]

    def assert_finalization(self, parent, run_id, response, batch):
        assert response.get("error") is None, response
        assert [step["step_id"] for step in response["steps"]] == ["close_batch"]
        committed = self.read_events(batch.runs / run_id / "events.jsonl")
        assert {
            event["flow"]: event["result"]["outputs"]
            for event in committed
            if event["event"] == "delegation_accepted"
        } == {
            "invoice-total": batch.outputs["calculate_amount"],
            "delivery-plan": batch.outputs["build_routes"],
        }
        assert parent.next(run_id, batch.submissions(response))["status"] == "done"
