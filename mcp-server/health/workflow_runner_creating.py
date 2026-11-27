"""Creates a child runner for a known isolated workflow."""

from typing import Protocol

from hc_checker import ClaudeRunning

"""
solid-name: WorkflowRunnerCreating
solid-category: abstraction
solid-description: Contract for creating isolated workflow review runners.
"""


class WorkflowRunnerCreating(Protocol):
    def make(self, run_id: str) -> ClaudeRunning: ...
