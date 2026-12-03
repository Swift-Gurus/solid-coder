"""Presents the completion contract to structured MCP clients."""

from collections.abc import Callable

from harness.delegation.delegation_wait import DelegationWait
from serialization.json_serializer import JsonSerializing

"""
solid-name: JsonDelegationWaitResponse
solid-category: service
solid-spec: [SPEC-081]
solid-description: Encodes the actionable wait for a workflow result in its structured response.
"""


class JsonDelegationWaitResponse:
    def __init__(
        self, decode: Callable[[str], dict], serializer: JsonSerializing
    ) -> None:
        self._decode = decode
        self._serializer = serializer

    def render(self, body: str, wait: DelegationWait, native: bool) -> str:
        response = self._decode(body)
        waiting = {"outstanding": wait.outstanding}
        if wait.parallel:
            waiting["action"] = (
                "wait_for_native_completion" if native else "join_with_flow_next"
            )
        else:
            waiting["retry_after_seconds"] = wait.retry_after_seconds
        response["wait"] = waiting
        return self._serializer.serialize(response)
