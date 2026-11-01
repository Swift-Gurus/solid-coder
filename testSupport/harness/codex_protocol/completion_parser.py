"""Correlates Codex MCP completions across native and response-item formats."""

import json
from collections.abc import MutableMapping

from pydantic import TypeAdapter, ValidationError

from testSupport.harness.codex.transcript.codex_transcript_tool_completion_event import (
    CodexTranscriptToolCompletionEvent,
)
from testSupport.harness.codex_protocol.mcp_result import CodexMcpResult
from testSupport.harness.codex_protocol.output_text import CodexOutputText
from testSupport.harness.codex_protocol.tool_call_event import CodexToolCallEvent
from testSupport.harness.codex_protocol.tool_output_event import CodexToolOutputEvent


# solid-name: CodexToolCompletionParser
# solid-category: test-support
# solid-description: Correlates MCP invocations with their responses and normalizes native and exec-wrapped result content without treating discovery or unanswered calls as completions.
class CodexToolCompletionParser:
    def parse(
        self, line: str, calls: MutableMapping[str, CodexToolCallEvent], tool: str
    ) -> CodexTranscriptToolCompletionEvent | None:
        try:
            native = CodexTranscriptToolCompletionEvent.model_validate_json(line)
        except ValidationError:
            native = None
        if native is not None:
            return native if native.tool == tool else None
        try:
            call = CodexToolCallEvent.model_validate_json(line)
        except ValidationError:
            call = None
        if call is not None:
            calls[call.call_id] = call
            return None
        try:
            output = CodexToolOutputEvent.model_validate_json(line)
        except ValidationError:
            return None
        call = calls.pop(output.call_id, None)
        if call is None or not call.invokes(tool):
            return None
        texts, is_error = self._response(output.texts)
        return CodexTranscriptToolCompletionEvent(
            timestamp=output.timestamp,
            tool=tool,
            result_text="\n".join(texts),
            call=call,
            is_error=is_error,
        )

    def failed(self, event: CodexTranscriptToolCompletionEvent) -> bool:
        if event.is_error:
            return True
        start = event.result_text.find("{")
        if start < 0:
            return False
        try:
            result, _ = json.JSONDecoder().raw_decode(event.result_text[start:])
        except json.JSONDecodeError:
            return False
        return isinstance(result, dict) and "error" in result

    def _response(self, blocks: list[str]) -> tuple[list[str], bool]:
        texts: list[str] = []
        is_error = False
        for text in blocks:
            try:
                result = CodexMcpResult.model_validate_json(text)
            except ValidationError:
                result = None
            if result is not None:
                nested, failed = self._response(
                    [block.text for block in result.content]
                )
                texts.extend(nested)
                is_error = is_error or result.is_error or failed
                continue
            try:
                content = TypeAdapter(list[CodexOutputText]).validate_json(text)
            except ValidationError:
                texts.append(text)
                is_error = is_error or text.startswith(
                    ("Script failed", "Script error:")
                )
            else:
                nested, failed = self._response([block.text for block in content])
                texts.extend(nested)
                is_error = is_error or failed
        return texts, is_error
