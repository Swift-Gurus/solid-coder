import json

from harness.serialization.structured_model_decoding import StructuredModelDecoding

from testSupport.harness.codex_protocol.mcp_result import CodexMcpResult

"""
solid-name: ReviewResponseDecoder
solid-category: unit-test
solid-description: Decodes registered MCP workflow tool responses into their public JSON payloads.
"""


class ReviewResponseDecoder(StructuredModelDecoding[dict]):
    def decode(self, value: object, description: str) -> dict:
        result = CodexMcpResult.model_validate(value)
        if result.is_error:
            raise AssertionError(f"{description}: {result}")
        return json.loads("\n".join(item.text for item in result.content))
