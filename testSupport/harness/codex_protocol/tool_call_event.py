"""Defines the typed invocation projection used by live protocol checks."""

import json
import re
from collections.abc import Callable
from datetime import datetime
from typing import Literal

from pydantic import AliasChoices, AliasPath, BaseModel, ConfigDict, Field

_SCRIPT_TOKENS = re.compile(
    r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|`(?:\\.|[^`\\])*`'
    r"|//[^\n]*|/\*.*?\*/|(?P<call>\btools\.(?P<namespace>mcp__[\w-]+)__(?P<tool>\w+)\s*\()",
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
    namespace: str | None = Field(
        default=None, validation_alias=AliasPath("payload", "namespace")
    )
    input: str = Field(
        validation_alias=AliasChoices(
            AliasPath("payload", "input"),
            AliasPath("payload", "arguments"),
        )
    )

    def invokes(self, tool: str, namespace: str | None = None) -> bool:
        if self.name != "exec":
            if namespace is not None:
                expected = namespace.replace("-", "_")
                if self.namespace is not None:
                    return (
                        self.name == tool
                        and self.namespace.replace("-", "_") == expected
                    )
                return self.name.replace("-", "_") == f"{expected}__{tool}"
            return self.name == tool or (
                self.name.startswith("mcp__") and self.name.rsplit("__", 1)[-1] == tool
            )
        return any(
            match["tool"] == tool
            and (
                namespace is None
                or match["namespace"].replace("-", "_") == namespace.replace("-", "_")
            )
            for match in _SCRIPT_TOKENS.finditer(self.input)
        )

    def arguments_for(
        self, tool: str, parse_javascript: Callable[[str, str], dict]
    ) -> dict:
        if self.name != "exec":
            arguments = json.loads(self.input)
        else:
            arguments = parse_javascript(self.input, tool)
        if not isinstance(arguments, dict):
            raise TypeError("MCP invocation arguments must be an object")
        return arguments
