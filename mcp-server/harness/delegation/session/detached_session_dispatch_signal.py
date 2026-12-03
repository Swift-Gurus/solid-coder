"""Wakes the external session supervisor after durable admission."""

from pathlib import Path

from harness.delegation.session.detached_session_process_spawner import (
    DetachedSessionProcessSpawning,
)
from harness.delegation.session.session_dispatch_signalling import (
    SessionDispatchSignalling,
)

"""
solid-name: DetachedSessionDispatchSignal
solid-category: service
solid-spec: [SPEC-080]
solid-description: Hands committed session scheduling to a project-owned out-of-process supervisor.
"""


class DetachedSessionDispatchSignal(SessionDispatchSignalling):
    def __init__(self, processes: DetachedSessionProcessSpawning) -> None:
        self._processes = processes

    def wake(self, root: Path, project: Path) -> None:
        try:
            self._processes.spawn(root, project, ["supervise"])
        except OSError:
            # Queued assignments remain durable. The next frontier wakes a fresh supervisor.
            return
