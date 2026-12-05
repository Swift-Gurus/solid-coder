"""Verifies ordinary work alongside native workflow offers."""

from collections.abc import Callable

"""
solid-name: ParallelDelegationFrontier
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Verifies the readiness of an owner alongside the native offers it issues.
"""


class ParallelDelegationFrontier:
    def __init__(
        self,
        assert_start_calls: Callable[[list[dict]], None],
        assert_ready: Callable[[dict], None],
    ) -> None:
        self._assert_start_calls = assert_start_calls
        self.assert_independent_step = assert_ready

    def subagent_calls(self, ready, count):
        assert ready.get("error") is None, ready
        calls = ready["delegations"]
        assert len(calls) == count
        self._assert_start_calls(calls)
        return calls
