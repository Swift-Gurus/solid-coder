"""Starts a supervisor or worker beyond the current MCP transport."""

import os
import subprocess
import sys
from pathlib import Path
from typing import Protocol

"""
solid-name: DetachedSessionProcessSpawning
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for starting an independent linked-session process in a fixed project.
"""


class DetachedSessionProcessSpawning(Protocol):
    def spawn(self, root: Path, project: Path, arguments: list[str]) -> None: ...


"""
solid-name: DetachedSessionProcessSpawner
solid-category: service
solid-spec: [SPEC-080]
solid-description: Launches an isolated process group with closed stdin and project-owned diagnostic output.
"""


class DetachedSessionProcessSpawner(DetachedSessionProcessSpawning):
    def __init__(self, entry_point: Path) -> None:
        self._entry_point = entry_point
        self._children: dict[int, subprocess.Popen] = {}

    def spawn(self, root: Path, project: Path, arguments: list[str]) -> None:
        project = project.resolve()
        root.mkdir(parents=True, exist_ok=True)
        environment = {
            **os.environ,
            "CLAUDE_PROJECT_DIR": str(project),
            "SOLID_CODER_SESSION_TYPE": "workflow",
        }
        environment.pop("CLAUDE_CODE_SESSION_ID", None)
        environment.pop("CLAUDE_CODE_SIMPLE", None)
        with (root / ".session-supervisor.log").open("ab") as diagnostics:
            process = subprocess.Popen(
                [
                    sys.executable,
                    str(self._entry_point),
                    str(root),
                    str(project),
                    *arguments,
                ],
                cwd=project,
                env=environment,
                stdin=subprocess.DEVNULL,
                stdout=diagnostics,
                stderr=diagnostics,
                close_fds=True,
                start_new_session=True,
            )
        self._children = {
            pid: child for pid, child in self._children.items() if child.poll() is None
        }
        self._children[process.pid] = process

    def alive(self, pid: int) -> bool:
        child = self._children.get(pid)
        if child is not None:
            return child.poll() is None
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return False
        except PermissionError:
            return True
        return True
