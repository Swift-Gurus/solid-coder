"""Drives bundled inline and parallel review parity runs."""

from collections.abc import Callable
from pathlib import Path

from parallel_delegation.linked_flow_process import LinkedFlowProcess

"""
solid-name: BundledReviewParityCase
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Drives inline and parallel review over the same prepared source and deterministic rule responses.
"""


class BundledReviewParityCase:
    def __init__(
        self,
        parent: LinkedFlowProcess,
        worker: Callable[[str], LinkedFlowProcess],
        target: Path,
        prospective: str,
        advance: Callable[[LinkedFlowProcess, dict], None],
        result: Callable[[str], tuple[dict, list[dict]]],
        damage_artifact: Callable[[str, str, dict], None],
    ) -> None:
        self._parent = parent
        self._worker = worker
        self.target = target
        self.prospective = prospective
        self._drive = advance
        self._result = result
        self._damage = damage_artifact
        self.delegated_starts: list[dict] = []

    def run_inline(self) -> tuple[dict, list[dict]]:
        started = self._begin("solid-file-review")
        self._drive(self._parent, started)
        return self._result(started["run_id"])

    def start_parallel(self) -> dict:
        return self._begin("solid-file-review-parallel")

    def run_parallel(self, damage: str | None = None) -> tuple[dict, list[dict]]:
        parent = self.start_parallel()
        for offer in reversed(parent["delegations"]):
            self._complete_rule(offer)
            if offer["arguments"]["flow"] == "frontmatter" and damage is not None:
                self._damage(damage, parent["run_id"], offer)
        settled = self._parent.call("flow_next", {"run_id": parent["run_id"]})
        if damage is not None:
            assert settled["status"] == "waiting", settled
            (retry,) = settled["delegations"]
            self._complete_rule(retry)
            settled = self._parent.call("flow_next", {"run_id": parent["run_id"]})
        assert settled["status"] == "done", settled
        return self._result(parent["run_id"])

    def _complete_rule(self, offer: dict) -> None:
        worker = self._worker(offer["arguments"]["delegation_id"])
        started = worker.call("flow_start", offer["arguments"])
        self.delegated_starts.append(started)
        self._drive(worker, started)

    def _begin(self, flow: str) -> dict:
        return self._parent.call(
            "flow_start",
            {
                "flow": flow,
                "isolated": True,
                "params": {
                    "target": {
                        "kind": "text",
                        "virtual_path": str(self.target),
                        "text": self.prospective,
                    },
                    "context_sources": [],
                },
            },
        )
