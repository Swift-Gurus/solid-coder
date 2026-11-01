"""Defines the typed invocation projection used by live protocol checks."""

import json
import re
from datetime import datetime
from typing import Literal

from pydantic import AliasChoices, AliasPath, BaseModel, ConfigDict, Field

from testSupport.harness.codex_protocol.javascript_arguments_parser import (
    JavaScriptArgumentsParser,
)

_SCRIPT_TOKENS = re.compile(
    r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|`(?:\\.|[^`\\])*`'
    r"|//[^\n]*|/\*.*?\*/|(?P<call>\btools\.mcp__[\w-]+__(?P<tool>\w+)\s*\()",
    re.DOTALL,
)

"""
solid-name: CodexToolCallEvent
solid-category: test-support
solid-description: Carries a timestamped Codex tool invocation and its correlation identity without decoding workflow submissions.
"""


class CodexToolCallEvent(BaseModel):
    model_config = ConfigDict(extra="ignore", frozen=True)

    timestamp: datetime
    event_type: Literal["response_item"] = Field(validation_alias="type")
    payload_type: Literal["custom_tool_call", "function_call"] = Field(
        validation_alias=AliasPath("payload", "type"),
    )
    call_id: str = Field(validation_alias=AliasPath("payload", "call_id"))
    name: str = Field(validation_alias=AliasPath("payload", "name"))
    input: str = Field(
        validation_alias=AliasChoices(
            AliasPath("payload", "input"),
            AliasPath("payload", "arguments"),
        )
    )

    def invokes(self, tool: str) -> bool:
        if self.name != "exec":
            return self.name == tool or (
                self.name.startswith("mcp__") and self.name.rsplit("__", 1)[-1] == tool
            )
        return any(
            match["tool"] == tool for match in _SCRIPT_TOKENS.finditer(self.input)
        )

    def arguments_for(self, tool: str) -> dict:
        if self.name != "exec":
            arguments = json.loads(self.input)
        else:
            arguments = JavaScriptArgumentsParser().parse(self.input, tool)
        if not isinstance(arguments, dict):
            raise TypeError("MCP invocation arguments must be an object")
        return arguments
