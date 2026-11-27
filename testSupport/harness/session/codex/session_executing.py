"""Execution boundary for captured Codex sessions."""

from pathlib import Path
from typing import Protocol

from testSupport.harness.session.live_session_request import LiveSessionRequest

"""
solid-name: CodexSessionExecuting
solid-category: abstraction
solid-description: Contract for executing captured Codex sessions.
"""


class CodexSessionExecuting(Protocol):
    def execute(
        self,
        request: LiveSessionRequest,
        environment: dict[str, str],
        result_path: Path,
        artifacts: Path,
    ) -> str: ...
