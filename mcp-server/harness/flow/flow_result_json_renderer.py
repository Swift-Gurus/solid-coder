"""solid-name: FlowResultJsonRenderer
solid-category: service
solid-spec: [SPEC-031]
solid-description: Renders flow execution results as structured JSON strings.
"""

from __future__ import annotations

import dataclasses
import json

from harness.flow.flow_next_result import FlowNextResult
from harness.flow.flow_result_rendering import FlowResultRendering
from harness.flow.flow_start_result import FlowStartResult


class FlowResultJsonRenderer(FlowResultRendering):
    def __init__(self, flat_renderer: FlowResultRendering | None = None) -> None:
        self._flat_renderer = flat_renderer

    def render_start(self, result: FlowStartResult) -> str:
        payload = self._payload(result)
        if result.steps and result.steps[0].submission_id is not None:
            if self._flat_renderer is None:
                raise ValueError("Flat JSON responses require an instruction renderer")
            payload = {
                "run_id": result.run_id,
                "status": result.status,
                "instructions": self._flat_renderer.render_start(
                    dataclasses.replace(result, delegations=[])
                ),
                **self._delegation_fields(payload),
            }
        return json.dumps(payload)

    def render_next(self, result: FlowNextResult) -> str:
        payload = self._payload(result)
        if result.steps and result.steps[0].submission_id is not None:
            if self._flat_renderer is None:
                raise ValueError("Flat JSON responses require an instruction renderer")
            payload = {
                "status": result.status,
                "instructions": self._flat_renderer.render_next(
                    dataclasses.replace(result, delegations=[])
                ),
                **self._delegation_fields(payload),
            }
        return json.dumps(payload)

    def _payload(self, result: FlowStartResult | FlowNextResult) -> dict:
        payload = dataclasses.asdict(result)
        for name in ("delegations", "wait"):
            if not payload[name]:
                del payload[name]
        return payload

    def _delegation_fields(self, payload: dict) -> dict:
        return {
            name: payload[name] for name in ("delegations", "wait") if name in payload
        }
