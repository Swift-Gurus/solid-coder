"""Controls the detached supervisor's restart boundary."""

import os
import signal
from pathlib import Path

from parallel_delegation.delegation_test_poll import DelegationTestPoll

"""
solid-name: DetachedSupervisorControl
solid-category: test-support
solid-spec: [SPEC-080]
solid-description: Stops a detached workflow supervisor and verifies that a replacement takes ownership.
"""


class DetachedSupervisorControl:
    def __init__(self, runs: Path, poll: DelegationTestPoll) -> None:
        self._lock = runs / ".session-supervisor.lock"
        self._poll = poll

    def stop(self) -> int:
        pid = self._pid()
        os.kill(pid, signal.SIGTERM)
        return pid

    def wait_for_replacement(self, original: int) -> None:
        self._poll.until(
            lambda: self._pid() != original,
            6,
            "The supervisor did not resume after process exit",
        )

    def _pid(self) -> int:
        return int(self._lock.read_text())
