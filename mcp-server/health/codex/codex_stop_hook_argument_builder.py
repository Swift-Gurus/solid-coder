"""Formats explicit Stop configuration for an isolated Codex child."""

import shlex
from pathlib import Path

from codex_hook_argument_building import CodexHookArgumentBuilding
from serialization.json_serializer import JsonSerializing

"""
solid-name: CodexStopHookArgumentBuilder
solid-category: service
solid-description: Formats isolated workflow Stop configuration.
"""


class CodexStopHookArgumentBuilder(CodexHookArgumentBuilding):
    def __init__(
        self,
        run_id: str,
        executable: str,
        script: Path,
        timeout: int,
        serializer: JsonSerializing,
    ) -> None:
        self._run_id = run_id
        self._executable = executable
        self._script = script
        self._timeout = timeout
        self._serializer = serializer

    def build(self) -> list[str]:
        command = shlex.join(
            [self._executable, str(self._script), "--run-id", self._run_id]
        )
        registration = (
            'hooks.Stop=[{hooks=[{type="command",command='
            + self._serializer.serialize(command)
            + f",timeout={self._timeout}"
            + "}]}]"
        )
        return ["-c", "features.hooks=true", "-c", registration]
