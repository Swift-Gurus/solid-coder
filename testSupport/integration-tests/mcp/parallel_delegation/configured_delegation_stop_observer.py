"""Observes Stop ownership during an actual nested native host run."""

import sys
import time
from collections.abc import Callable
from pathlib import Path

from harness.run.event_replayer import EventParser

_STOP_SUPPORT = Path(__file__).resolve().parents[2] / "hooks/stop"
sys.path.insert(0, str(_STOP_SUPPORT))

from stop_process_client import StopProcessClient

"""
solid-name: ConfiguredDelegationStopObserver
solid-category: test-support
solid-spec: [SPEC-080]
solid-description: Captures the real Stop decisions for both owners while a configured host's grandchild is active.
"""


class ConfiguredDelegationStopObserver:
    def __init__(
        self, project: Path, repository: Path, environment: dict[str, str]
    ) -> None:
        self._stop = StopProcessClient(project, repository, environment=environment)
        self._events = EventParser()

    def observe(self, owner: Path, finished: Callable[[], bool]) -> dict | None:
        deadline = time.monotonic() + 90
        while not finished() and time.monotonic() < deadline:
            outer = self._read(owner)
            for child in outer:
                if child.get("event") != "delegation_admitted":
                    continue
                coordinator = owner / child["log_dir"]
                for grandchild in self._read(coordinator):
                    if grandchild.get("event") != "delegation_admitted":
                        continue
                    history = self._read(coordinator / grandchild["log_dir"])
                    if history and history[-1]["event"] not in {
                        "run_completed",
                        "run_failed",
                        "run_timed_out",
                    }:
                        return {
                            "parent_run_id": child["run_id"],
                            "coordinator_run_id": child["child_run_id"],
                            "grandchild_run_id": grandchild["child_run_id"],
                            "parent": self._stop.stop(child["run_id"]),
                            "coordinator": self._stop.stop(child["child_run_id"]),
                        }
            time.sleep(0.05)
        return None

    def _read(self, directory: Path) -> list[dict]:
        events = directory / "events.jsonl"
        try:
            return self._events.parse(events.read_text().splitlines())
        except FileNotFoundError:
            return []
