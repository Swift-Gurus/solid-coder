"""Submits deterministic review answers to genuine workflow instructions."""

import json

from parallel_delegation.mcp_endpoint import DelegationMcpEndpoint


class DelegationReviewScript:
    def preparation(self, endpoint: DelegationMcpEndpoint) -> dict:
        started = endpoint.call(
            "flow_start", {"flow": "acceptance-review-parent", "isolated": True}
        )
        assert [step["step_id"] for step in started["steps"]] == ["prepare"], started
        return started

    def submission(self, step: dict) -> dict:
        prompt = step["prompt"]
        if prompt.startswith("Inspect "):
            symbol = prompt.splitlines()[0].removeprefix("Inspect ").removesuffix(".")
            return {"finding": f"{symbol} finding"}
        if prompt.startswith("Validate the finding"):
            return {"accepted": True}
        if prompt.startswith("Prepare a report heading"):
            return {"heading": "Prospective review"}
        assert prompt.startswith("Published results"), step
        return {"report_ready": True}

    def prompt_value(self, prompt: str, label: str) -> object:
        return json.JSONDecoder().raw_decode(prompt.split(f"{label}\n", 1)[1])[0]
