"""Runs commands through injected execution and JSON parsing boundaries."""

import json

from harness.serialization.json_loading import JsonLoader, JsonLoading
from process.subprocess.subprocess_error import SubprocessError
from process.subprocess.subprocess_running import SubprocessRunning

_DEFAULT_JSON_LOADER: JsonLoading = JsonLoader()


"""
solid-name: SubprocessJsonRunner
solid-category: service
solid-spec: [SPEC-075]
solid-description: Produces parsed results from subprocess commands.
"""


class SubprocessJsonRunner:
    """Runs a subprocess command and parses stdout as JSON.

    Reuses SubprocessRunning for execution; adds JSON parsing and error raising.
    """

    def __init__(
        self, runner: SubprocessRunning, loader: JsonLoading = _DEFAULT_JSON_LOADER
    ) -> None:
        self._runner = runner
        self._loader = loader

    def run(
        self, cmd: list, timeout: int | None = None, stdin=None, cwd: str | None = None
    ) -> object:
        runner_kwargs: dict = {"timeout": timeout, "stdin": stdin}
        if cwd is not None:
            runner_kwargs["cwd"] = cwd
        try:
            success, stdout, stderr = self._runner.run(cmd, **runner_kwargs)
        except SubprocessError:
            raise
        except Exception as exc:  # noqa: BLE001 — Subprocess boundary normalizes arbitrary runner failures into explicit SubprocessError results.
            raise SubprocessError(f"`{cmd[0]}` failed: {exc}")
        if not success:
            label = " ".join(cmd[:2])
            raise SubprocessError(
                f"`{label}` exited with error" + (f":\n{stderr}" if stderr else "")
            )
        try:
            return self._loader.safe_load(stdout)
        except json.JSONDecodeError as exc:
            raise SubprocessError(f"`{cmd[0]}` produced invalid JSON: {exc}")
