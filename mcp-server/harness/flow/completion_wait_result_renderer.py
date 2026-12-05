"""Applies completion-driven wait instructions to workflow results."""

from collections.abc import Callable
from typing import TypeVar

from harness.delegation.delegation_wait import DelegationWait
from harness.flow.flow_next_result import FlowNextResult
from harness.flow.flow_result_rendering import FlowResultRendering
from harness.flow.flow_start_result import FlowStartResult

Result = TypeVar("Result", FlowStartResult, FlowNextResult)

"""
solid-name: CompletionWaitResultRenderer
solid-category: decorator
solid-spec: [SPEC-081]
solid-description: Adds the configured completion wait representation to an ordinary flow result.
"""


class CompletionWaitResultRenderer(FlowResultRendering):
    def __init__(
        self,
        renderer: FlowResultRendering,
        waiting: Callable[[str, DelegationWait, bool], str],
        replace: Callable,
    ) -> None:
        self._renderer = renderer
        self._waiting = waiting
        self._replace = replace

    def render_start(self, result: FlowStartResult) -> str:
        return self._render(result, self._renderer.render_start)

    def render_next(self, result: FlowNextResult) -> str:
        return self._render(result, self._renderer.render_next)

    def _render(self, result: Result, render: Callable[[Result], str]) -> str:
        if result.wait is None:
            return render(result)
        return self._waiting(
            render(self._replace(result, wait=None)),
            result.wait,
            bool(result.delegations),
        )
