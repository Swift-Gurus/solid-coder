"""Observes configured workers through their progress markers."""

from pathlib import Path

from parallel_delegation.delegation_test_poll import DelegationTestPoll

"""
solid-name: DetachedWorkerProgress
solid-category: test-support
solid-spec: [SPEC-080]
solid-description: Observes detached workflow workers reaching their start and completion checkpoints.
"""


class DetachedWorkerProgress:
    def __init__(self, control: Path, poll: DelegationTestPoll) -> None:
        self._control = control
        self._poll = poll

    def wait_for_started(self, count: int, timeout: float = 6) -> set[str]:
        started: set[str] = set()

        def reached_count() -> bool:
            started.update(path.stem for path in self._control.glob("*.started"))
            return len(started) >= count

        self._poll.until(
            reached_count, timeout, f"Fewer than {count} detached workers started"
        )
        return started

    def wait_for_finished(self, token: str) -> None:
        self._poll.until(
            (self._control / f"{token}.finished").exists,
            8,
            f"The detached workflow worker {token} did not finish",
        )
