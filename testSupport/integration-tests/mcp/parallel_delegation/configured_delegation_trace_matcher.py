"""Matches a provider transcript to an exact workflow tool call."""

from collections.abc import Callable

_WORKFLOW_NAMESPACE = "mcp__solid_coder_flow_engine"

"""
solid-name: ConfiguredDelegationTraceMatcher
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Finds a workflow participant's transcript using its tool calls and session criteria.
"""


class ConfiguredDelegationTraceMatcher:
    def __init__(
        self,
        calls: Callable[[list[dict], str, str], list[tuple[dict, str, object]]],
        decode: Callable[[object], dict],
    ) -> None:
        self._calls = calls
        self._decode = decode

    def find(
        self,
        traces: list[list[dict]],
        participant: Callable[[list[dict]], bool],
        tool: str,
        match: Callable[[dict, dict], bool],
    ) -> list[dict]:
        (trace,) = [
            trace
            for trace in traces
            if participant(trace)
            and any(
                match(args, self._decode(result))
                for args, _, result in self._calls(trace, tool, _WORKFLOW_NAMESPACE)
            )
        ]
        return trace
