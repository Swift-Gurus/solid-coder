"""
solid-name: TerminalMessageResolver
solid-category: service
solid-spec: [SPEC-031]
solid-description: Resolves the terminal message to display when a flow completes.
"""

from __future__ import annotations

from harness.execution.terminal_message_resolving import TerminalMessageResolving

_TERMINAL_MESSAGES = {
    "done": "Flow complete.",
    "failed": "Flow already failed.",
    "timed_out": "Flow already timed out.",
}


class TerminalMessageResolver(TerminalMessageResolving):
    def resolve(self, error: str | None, status: str | None) -> str | None:
        if error:
            return error
        return _TERMINAL_MESSAGES.get(status)
