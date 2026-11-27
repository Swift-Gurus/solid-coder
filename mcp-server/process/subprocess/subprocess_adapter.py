"""
solid-description: Executes a subprocess command and returns its success status and captured output.
solid-category: service
solid-tags: [hook]
"""

import subprocess
from collections.abc import Callable

from process.subprocess.subprocess_error import SubprocessError
from process.subprocess.subprocess_running import SubprocessRunning

"""
solid-name: SubprocessAdapter
solid-category: service
solid-description: Executes child processes with configurable contexts and captures complete execution results.
"""


class SubprocessAdapter(SubprocessRunning):
    """Boundary adapter: wraps subprocess.run for injection.

    subprocess.run is a global stdlib function (not developer-owned, cannot be
    subclassed) — this adapter satisfies the OCP Boundary Adapter exception.
    Kept independent of the flow engine's SubprocessScriptRunner: this module is
    imported by core hook infrastructure repo-wide and must not depend on the
    harness package.
    """

    def __init__(
        self,
        environment: dict[str, str] | None = None,
        arguments: tuple[str, ...] = (),
        capture: Callable[[str | bytes | None, str | bytes | None], None] | None = None,
    ) -> None:
        self._environment = dict(environment) if environment is not None else None
        self._arguments = arguments
        self._capture = capture

    def run(
        self, cmd: list, timeout: int | None = None, stdin=None, cwd: str | None = None
    ) -> tuple:
        kwargs: dict = {}
        if timeout is not None:
            kwargs["timeout"] = timeout
        if stdin is not None:
            kwargs["stdin"] = stdin
        if cwd is not None:
            kwargs["cwd"] = cwd
        if self._environment is not None:
            kwargs["env"] = self._environment
        try:
            result = subprocess.run(
                [*cmd, *self._arguments] if self._arguments else cmd,
                capture_output=True,
                text=True,
                check=False,
                **kwargs,
            )
            if self._capture is not None:
                self._capture(result.stdout, result.stderr)
            return result.returncode == 0, result.stdout.strip(), result.stderr.strip()
        except subprocess.TimeoutExpired as error:
            if self._capture is not None:
                self._capture(error.stdout, error.stderr)
            raise SubprocessError(f"`{cmd[0]}` timed out after {timeout}s")
