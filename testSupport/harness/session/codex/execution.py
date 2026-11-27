"""Coordinates session invocation and outcome diagnostics."""

from collections.abc import Callable
from pathlib import Path
from subprocess import CompletedProcess, TimeoutExpired

from testSupport.harness.session.codex.session_executing import CodexSessionExecuting
from testSupport.harness.session.live_session_request import LiveSessionRequest

"""
solid-name: CodexSessionExecution
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Coordinates integration-session execution and preserves diagnostics for each outcome.
"""


class CodexSessionExecution(CodexSessionExecuting):
    def __init__(
        self,
        invoke: Callable[
            [LiveSessionRequest, dict[str, str], Path], CompletedProcess[str]
        ],
        write: Callable[[Path, str | bytes | None, str | bytes | None], None],
        timeout_error: type[TimeoutExpired],
    ) -> None:
        self._invoke = invoke
        self._write = write
        self._timeout_error = timeout_error

    def execute(
        self,
        request: LiveSessionRequest,
        environment: dict[str, str],
        result_path: Path,
        artifacts: Path,
    ) -> str:
        try:
            process = self._invoke(request, environment, result_path)
        except self._timeout_error as error:
            self._write(artifacts, error.stdout, error.stderr)
            raise
        self._write(artifacts, process.stdout, process.stderr)
        if process.returncode != 0:
            raise RuntimeError(
                f"Codex session failed: {process.stderr or process.stdout}"
            )
        return process.stdout
