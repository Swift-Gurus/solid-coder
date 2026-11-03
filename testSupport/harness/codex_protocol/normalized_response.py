"""Carries normalized response content and its transport evidence."""

from dataclasses import dataclass

"""
solid-name: NormalizedCodexToolResponse
solid-category: model
solid-spec: [SPEC-077]
solid-description: Records normalized response text, failure status and MCP response confirmation.
"""


@dataclass(frozen=True)
class NormalizedCodexToolResponse:
    texts: list[str]
    is_error: bool
    has_mcp_response: bool
