"""Signals that the client cancelled a held workflow wait."""

from __future__ import annotations

"""
solid-name: FlowWaitCancelled
solid-category: error
solid-spec: [SPEC-081]
solid-description: Non-terminal signal that a held completion wait was cancelled and the workflow can be resumed.
"""


class FlowWaitCancelled(RuntimeError):
    def __init__(
        self,
        message: str = "MCP completion wait cancelled; the workflow can be resumed",
    ) -> None:
        super().__init__(message)
