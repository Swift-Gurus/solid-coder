"""
solid-description: Responds to Stop hook events with allow or block decisions.
solid-category: service
solid-tags: [hook]
"""

import sys

from hooks.response.hook_responding import HookResponding
from hooks.support.hook_utils import OutputWriting
from stdio.outgoing.stdout_writer import StdoutWriter

_DEFAULT_OUTPUT: OutputWriting = StdoutWriter()


class StopHookResponder(HookResponding):
    """Sends Claude Stop/SubagentStop hook protocol responses — flat decision/reason,
    unlike PreToolUse's nested hookSpecificOutput (see HookResponder). Stop events carry
    no tool_input, so updated_input is always ignored."""

    def __init__(
        self, output: OutputWriting = _DEFAULT_OUTPUT, exit_fn=sys.exit
    ) -> None:
        self._output = output
        self._exit = exit_fn

    def allow(
        self, additional_context: str = "", updated_input: dict | None = None
    ) -> None:
        if additional_context:
            self._output.write_payload(
                {
                    "hookSpecificOutput": {
                        "hookEventName": "Stop",
                        "additionalContext": additional_context,
                    }
                }
            )
        self._exit(0)

    def block(self, reason: str, additional_context: str = "") -> None:
        payload: dict = {"decision": "block", "reason": reason}
        if additional_context:
            payload["hookSpecificOutput"] = {
                "hookEventName": "Stop",
                "additionalContext": additional_context,
            }
        self._output.write_payload(payload)
        self._exit(0)
