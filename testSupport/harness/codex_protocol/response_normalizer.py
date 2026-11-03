"""Normalizes native and wrapped MCP responses."""

from collections.abc import Callable

from testSupport.harness.codex_protocol.mcp_result import CodexMcpResult
from testSupport.harness.codex_protocol.normalized_response import (
    NormalizedCodexToolResponse,
)
from testSupport.harness.codex_protocol.output_text import CodexOutputText

"""
solid-name: CodexToolResponseNormalizer
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Produces consistent Codex response text and transport failure status.
"""


class CodexToolResponseNormalizer:
    def __init__(
        self,
        decode_mcp: Callable[[str], CodexMcpResult],
        decode_blocks: Callable[[str], list[CodexOutputText]],
        decode_errors: tuple[type[Exception], ...],
    ) -> None:
        self._decode_mcp = decode_mcp
        self._decode_blocks = decode_blocks
        self._decode_errors = decode_errors

    def normalize(self, blocks: list[str]) -> NormalizedCodexToolResponse:
        texts: list[str] = []
        is_error = False
        has_mcp_response = False
        for text in blocks:
            try:
                result = self._decode_mcp(text)
            except self._decode_errors:
                result = None
            if result is not None:
                nested = self.normalize([block.text for block in result.content])
                texts.extend(nested.texts)
                is_error = is_error or result.is_error or nested.is_error
                has_mcp_response = True
                continue
            try:
                content = self._decode_blocks(text)
            except self._decode_errors:
                texts.append(text)
                is_error = is_error or text.startswith(
                    ("Script failed", "Script error:")
                )
            else:
                nested = self.normalize([block.text for block in content])
                texts.extend(nested.texts)
                is_error = is_error or nested.is_error
                has_mcp_response = has_mcp_response or nested.has_mcp_response
        return NormalizedCodexToolResponse(
            texts=texts, is_error=is_error, has_mcp_response=has_mcp_response
        )
