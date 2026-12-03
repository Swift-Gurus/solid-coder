"""Holds project leadership while session work or registered workers remain."""

import os
from collections.abc import Callable
from fcntl import LOCK_EX, LOCK_NB, flock
from pathlib import Path

from harness.delegation.session.session_work_supervisor import SessionWorkSupervisor

"""
solid-name: SessionSupervisorLoop
solid-category: service
solid-spec: [SPEC-080]
solid-description: Serializes project supervisor ownership and lets one standby recover handoff after exit.
"""


class SessionSupervisorLoop:
    def __init__(
        self,
        supervisor: SessionWorkSupervisor,
        pause: Callable[[float], None],
    ) -> None:
        self._supervisor = supervisor
        self._pause = pause

    def run(self, root: Path, project: Path) -> None:
        with (
            (root / ".session-supervisor-wake.lock").open("a") as standby,
            (root / ".session-supervisor.lock").open("a+") as leader,
        ):
            try:
                flock(standby, LOCK_EX | LOCK_NB)
            except BlockingIOError:
                return
            flock(leader, LOCK_EX)
            standby.close()
            leader.seek(0)
            leader.truncate()
            leader.write(f"{os.getpid()}\n")
            leader.flush()
            while self._supervisor.advance(root, project):
                self._pause(0.1)
