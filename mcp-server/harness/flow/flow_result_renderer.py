from __future__ import annotations

import json
from dataclasses import asdict

from harness.execution.terminal_message_resolving import TerminalMessageResolving
from harness.flow.flat_retry_flow_next_result import FlatRetryFlowNextResult
from harness.flow.flow_next_result import FlowNextResult
from harness.flow.flow_result_rendering import FlowResultRendering
from harness.flow.flow_start_result import FlowStartResult
from harness.step.step_rendering import StepRendering
from harness.template.template_value_rendering import TemplateValueRendering

"""
solid-name: FlowResultRenderer
solid-category: service
solid-spec: [SPEC-031]
solid-description: Renders flow execution results for agent consumption.
"""


class FlowResultRenderer(FlowResultRendering):
    def __init__(
        self,
        step_renderer: StepRendering,
        terminal_message_resolver: TerminalMessageResolving,
        retry_renderer: TemplateValueRendering[FlatRetryFlowNextResult] | None = None,
    ) -> None:
        self._step_renderer = step_renderer
        self._terminal_message_resolver = terminal_message_resolver
        self._retry_renderer = retry_renderer

    def render_start(self, result: FlowStartResult) -> str:
        message = self._terminal_message_resolver.resolve(result.error, result.status)
        if message is not None:
            return message
        body = self._render_frontier(
            result, self._step_renderer.render_steps(result.steps)
        )
        if result.isolated:
            header = f'run_id: {result.run_id}\n\nPass run_id="{result.run_id}" on every flow_next call for this run.'
            return f"{header}\n\n{body}"
        return body

    def render_next(self, result: FlowNextResult) -> str:
        message = self._terminal_message_resolver.resolve(result.error, result.status)
        if message is not None:
            return message
        if (
            isinstance(result, FlatRetryFlowNextResult)
            and self._retry_renderer is not None
        ):
            return self._retry_renderer.render(result)
        return self._render_frontier(
            result, self._step_renderer.render_steps(result.steps)
        )

    def _render_frontier(
        self, result: FlowStartResult | FlowNextResult, body: str
    ) -> str:
        sections = [body] if body else []
        if result.delegations:
            calls = "\n".join(json.dumps(asdict(call)) for call in result.delegations)
            sections.append(
                "Launch one native subagent per distinct delegation_id below, respecting host capacity. "
                "Continue any parent steps while those workers run. Each subagent must use the "
                "child run_id returned by flow_start on every flow_next call until its workflow finishes. "
                "Reoffers reuse the same delegation_id. Report a native launch failure as "
                'flow_next.delegation_failures with [{"delegation_id": "...", "reason": "..."}].'
                f"\n{calls}"
            )
        if result.wait is not None:
            sections.append(
                f"Waiting for {result.wait.outstanding} delegated workflows. "
                f"Call flow_next without outputs after {result.wait.retry_after_seconds:g} seconds."
            )
        return "\n\n".join(sections)
