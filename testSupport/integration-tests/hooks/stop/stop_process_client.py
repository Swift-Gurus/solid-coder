"""Calls the production Stop boundary for integration checks."""

import json
import os
import subprocess
import sys
from pathlib import Path

from stop_calling import StopCalling

"""
solid-name: StopProcessClient
solid-category: unit-test
solid-description: Supports integration verification of workflow stopping.
"""


class StopProcessClient(StopCalling):
    def __init__(
        self,
        project: Path,
        plugin: Path,
        session_id: str = "child",
        environment: dict[str, str] | None = None,
    ) -> None:
        self._project = project
        self._session_id = session_id
        self._environment = environment or {}
        self._script = plugin / "mcp-server/hooks/on_stop.py"

    def stop(
        self, run_id: str | None, repeated: bool = False, transcript: Path | None = None
    ) -> dict:
        command = [sys.executable, str(self._script)]
        if run_id is not None:
            command.extend(["--run-id", run_id])
        result = subprocess.run(
            command,
            input=json.dumps(
                {
                    "session_id": self._session_id,
                    "cwd": str(self._project),
                    "stop_hook_active": repeated,
                    "transcript_path": str(transcript) if transcript else None,
                }
            ),
            text=True,
            capture_output=True,
            cwd=self._project,
            env={
                **os.environ,
                "CLAUDE_PROJECT_DIR": str(self._project),
                "SOLID_CODER_SESSION_TYPE": "workflow",
                **self._environment,
            },
            timeout=30,
            check=True,
        )
        return json.loads(result.stdout) if result.stdout.strip() else {}
