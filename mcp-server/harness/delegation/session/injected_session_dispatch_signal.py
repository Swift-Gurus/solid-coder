"""Wakes a supervisor for an injected in-memory session backend."""

from pathlib import Path
from threading import Lock, Thread

from harness.delegation.session.session_dispatch_signalling import (
    SessionDispatchSignalling,
)
from harness.delegation.session.session_supervisor_loop import SessionSupervisorLoop

"""
solid-name: InjectedSessionDispatchSignal
solid-category: adapter
solid-spec: [SPEC-080]
solid-description: Schedules an injected transport while retaining the same persisted dispatch and capacity rules.
"""


class InjectedSessionDispatchSignal(SessionDispatchSignalling):
    def __init__(self, loop: SessionSupervisorLoop) -> None:
        self._loop = loop
        self._guard = Lock()
        self._thread: Thread | None = None

    def wake(self, root: Path, project: Path) -> None:
        with self._guard:
            if self._thread is not None and self._thread.is_alive():
                return
            self._thread = Thread(
                target=self._loop.run, args=(root, project), daemon=True
            )
            self._thread.start()
