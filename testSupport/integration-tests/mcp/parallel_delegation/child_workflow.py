"""Claims and drives a delegated rule through its own registered tools."""

from dataclasses import dataclass

from parallel_delegation.mcp_endpoint import DelegationMcpEndpoint
from parallel_delegation.review_script import DelegationReviewScript


@dataclass(frozen=True)
class DelegationChildWorkflow:
    endpoint: DelegationMcpEndpoint
    call: dict
    started: dict

    @property
    def run_id(self) -> str:
        return self.started["run_id"]

    @property
    def delegation_id(self) -> str:
        return self.call["arguments"]["delegation_id"]

    def finish(self, script: DelegationReviewScript) -> None:
        current = self.started
        for expected_step in ("inspect", "publish"):
            assert [step["step_id"] for step in current["steps"]] == [expected_step]
            step = current["steps"][0]
            current = self.endpoint.next(
                self.run_id, {step["instance_id"]: script.submission(step)}
            )
            assert current.get("error") is None, current
        assert current["status"] == "done", current
