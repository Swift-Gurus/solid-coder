"""Creates production workflow runners inside a captured test session."""

from pathlib import Path
from typing import Protocol

from workflow_runner_creating import WorkflowRunnerCreating

from testSupport.harness.session.live_session_request import LiveSessionRequest

"""
solid-name: WorkflowSessionRunnersCreating
solid-category: abstraction
solid-description: Contract for constructing captured workflow review runners.
"""


class WorkflowSessionRunnersCreating(Protocol):
    def make(
        self,
        request: LiveSessionRequest,
        environment: dict[str, str],
        artifacts: Path,
    ) -> WorkflowRunnerCreating: ...
