"""Checks typed bindings for dynamically discovered delegated workflows."""

import json
from collections.abc import Callable

"""
solid-name: GenericDelegationBindings
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Verifies delegated child identity and persisted input bindings for dynamically discovered workflows.
"""


class GenericDelegationBindings:
    def __init__(self, check_start: Callable[[dict], None]) -> None:
        self._check_start = check_start

    def assert_children(self, batch, run_id, children):
        assert set(children) == {"invoice-total", "delivery-plan"}
        assert len({child.run_id for child in children.values()}) == 2
        assert len({child.delegation_id for child in children.values()}) == 2
        prepared = batch.outputs["prepare_batch"]
        bindings = {
            "invoice-total": {"purchase": prepared["purchase"]},
            "delivery-plan": {"destinations": prepared["destinations"]},
        }
        for flow, child in children.items():
            self._check_start(child.call)
            child_log = batch.runs / run_id / "logs" / "delegate" / child.delegation_id
            bound = json.loads((child_log / "run-metadata.json").read_text())["params"]
            assert json.dumps(bound, sort_keys=True) == json.dumps(
                bindings[flow], sort_keys=True
            )
