"""Decodes the workflow and collaboration calls recorded by Codex."""

import json

"""
solid-name: ConfiguredDelegationTraceCalls
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Decodes recorded workflow and collaboration calls for configured host verification.
"""


class ConfiguredDelegationTraceCalls:
    def calls(
        self, trace: list[dict], name: str, namespace: str
    ) -> list[tuple[dict, str, object]]:
        payloads = [
            event["payload"] for event in trace if event.get("type") == "response_item"
        ]
        outputs = {
            payload["call_id"]: payload["output"]
            for payload in payloads
            if payload.get("type") == "function_call_output"
        }
        return [
            (
                json.loads(payload["arguments"]),
                payload["call_id"],
                outputs[payload["call_id"]],
            )
            for payload in payloads
            if payload.get("type") == "function_call"
            and payload.get("name") == name
            and payload.get("namespace") == namespace
            and payload.get("call_id") in outputs
        ]
