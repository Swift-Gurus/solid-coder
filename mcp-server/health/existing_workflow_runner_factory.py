"""Adapts an existing runner to workflow-scoped construction."""

from hc_checker import ClaudeRunning
from workflow_runner_creating import WorkflowRunnerCreating

"""
solid-name: ExistingWorkflowRunnerFactory
solid-category: factory
solid-description: Provides existing workflow review runners.
"""


class ExistingWorkflowRunnerFactory(WorkflowRunnerCreating):
    def __init__(self, runner: ClaudeRunning) -> None:
        self._runner = runner

    def make(self, run_id: str) -> ClaudeRunning:
        return self._runner
