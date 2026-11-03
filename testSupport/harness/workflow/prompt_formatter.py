"""Formats live workflow prompts using the existing invocation instruction."""

from collections.abc import Callable

from testSupport.harness.workflow.live_workflow_scenario import LiveWorkflowScenario

"""
solid-name: LiveWorkflowPromptFormatter
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Formats workflow prompts with parent-session ownership and supplied model context.
"""


class LiveWorkflowPromptFormatter:
    def __init__(
        self, parent_session_id: str, instruction: Callable[[str, str], str]
    ) -> None:
        self._parent = parent_session_id
        self._instruction = instruction

    def format(self, scenario: LiveWorkflowScenario) -> str:
        model_context = (
            f"{scenario.model_context}\n\n" if scenario.model_context else ""
        )
        return (
            f"# spawned-by: {self._parent}\n\n"
            + model_context
            + self._instruction(
                workflow_id=scenario.workflow_id,
                parameters_json=scenario.parameters.model_dump_json(),
            )
        )
