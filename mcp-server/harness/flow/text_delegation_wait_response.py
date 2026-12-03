"""Explains the next action while a workflow is waiting on delegated work."""

from harness.delegation.delegation_wait import DelegationWait

"""
solid-name: TextDelegationWaitResponse
solid-category: service
solid-spec: [SPEC-081]
solid-description: Describes the driver action for a native, automatic-session, or legacy wait.
"""


class TextDelegationWaitResponse:
    def __init__(self, native_instructions: str) -> None:
        self._native_instructions = native_instructions

    def render(self, body: str, wait: DelegationWait, native: bool) -> str:
        instruction = self._instruction(wait, native)
        return "\n\n".join(filter(None, (body.rstrip(), instruction)))

    def _instruction(self, wait: DelegationWait, native: bool) -> str:
        if wait.parallel:
            if native:
                return self._native_instructions
            return "Call flow_next without outputs once to join the parallel group."
        return (
            f"Waiting for {wait.outstanding} delegated workflows. "
            f"Call flow_next without outputs after {wait.retry_after_seconds:g} seconds."
        )
