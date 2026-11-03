"""Invokes the configured session process with isolated execution context."""

import subprocess
from collections.abc import Callable
from pathlib import Path

from testSupport.harness.session.live_session_request import LiveSessionRequest

"""
solid-name: CodexSessionProcess
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Invokes integration-session processes using configured commands and child execution context.
"""


class CodexSessionProcess:
    def __init__(
        self,
        command: Callable[[LiveSessionRequest, Path], list[str]],
        process: Callable[..., subprocess.CompletedProcess[str]],
    ) -> None:
        self._command = command
        self._process = process

    def invoke(
        self,
        request: LiveSessionRequest,
        environment: dict[str, str],
        result_path: Path,
    ) -> subprocess.CompletedProcess[str]:
        return self._process(
            self._command(request, result_path),
            check=False,
            input=request.prompt,
            capture_output=True,
            text=True,
            timeout=request.timeout,
            cwd=str(request.project_root),
            env=environment
            | {
                "RUST_LOG": (
                    "warn,codex_mcp=debug,codex_mcp_extension=debug,"
                    "codex_core::mcp_tool_exposure=debug"
                ),
            },
        )
