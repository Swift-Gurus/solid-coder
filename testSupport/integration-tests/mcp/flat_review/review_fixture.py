import re
from dataclasses import dataclass

from argument_validation.mcp_rpc_client import McpRpcClient
from harness.run.flow_run_orchestrating import FlowRunOrchestrating
from harness.serialization.structured_model_decoding import StructuredModelDecoding

"""
solid-name: FlatReviewFixture
solid-category: unit-test
solid-spec: [SPEC-079]
solid-description: Drives registered workflow tools with source-backed scripted cast classifications.
"""


@dataclass(frozen=True)
class FlatReviewFixture:
    client: McpRpcClient
    flow: FlowRunOrchestrating
    parameters: dict
    decoder: StructuredModelDecoding[dict]

    def start(
        self, flow: str = "solid-gate-on-write", params: dict | None = None
    ) -> dict:
        response = self.client.call(
            "flow_start",
            {
                "flow": flow,
                "params": self.parameters if params is None else params,
                "isolated": True,
            },
        )
        return self.decoder.decode(response["result"], "flow_start")

    def submit_type_inspection(self, started: dict) -> tuple[str, dict]:
        identity = re.search(
            r"\b(a\d+)(?=: target type-inspection:| · CatalogService · lsp/classify_type_inspections)",
            started["instructions"],
        )
        if identity is None:
            raise AssertionError(
                "The public response did not address the selected cast"
            )
        submission_id = identity.group(1)
        remaining = self.submit_results(
            started,
            [
                {
                    "id": submission_id,
                    "result": {
                        "classification": "ABSTRACTION_BYPASS",
                        "additional_info": {
                            "reasoning": "The cast narrows the injected CatalogStoring contract to access concrete-store behavior.",
                            "evidence": "store as? MemoryCatalogStore selects memory.rawValue(for: key).",
                        },
                    },
                }
            ],
        )
        return submission_id, remaining

    def submit_results(self, started: dict, submissions: list[dict]) -> dict:
        response = self.client.call(
            "flow_next",
            {"run_id": started["run_id"], "outputs": {"submissions": submissions}},
        )
        return self.decoder.decode(response["result"], "flow_next")
