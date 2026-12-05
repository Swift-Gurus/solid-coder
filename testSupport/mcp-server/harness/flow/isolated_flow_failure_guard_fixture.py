"""Builds an isolated flow failure guard over controlled collaborators."""

from pathlib import Path
from unittest.mock import MagicMock, Mock

from harness.flow.flow_stepping import FlowStepping
from harness.flow.isolated_flow_failure_guard import IsolatedFlowFailureGuard
from harness.models import RunState
from harness.run.active_run_locating import ActiveRunLocating
from harness.run.active_run_location import ActiveRunLocation
from harness.run.event_appender import EventAppending
from harness.run.event_replaying import EventReplaying
from harness.storage.run_locking import RunLocking

"""
solid-name: IsolatedFlowFailureGuardFixture
solid-category: factory
solid-spec: [SPEC-081]
solid-description: Assembles an isolated flow failure guard whose stepper raises a chosen error for an in-progress run.
"""


class IsolatedFlowFailureGuardFixture:
    RUN_ID = "run-1"

    def __init__(self, error: Exception) -> None:
        self.stepper = Mock(spec=FlowStepping)
        self.stepper.flow_next.side_effect = error
        self.appender = Mock(spec=EventAppending)
        locator = Mock(spec=ActiveRunLocating)
        locator.locate.return_value = ActiveRunLocation(
            run_id=self.RUN_ID,
            base_dir=Path("base"),
            run_dir=Path("base/run"),
            events_path="base/run/events.jsonl",
            workflow_path="base/run/workflow.json",
        )
        replayer = Mock(spec=EventReplaying)
        replayer.replay.return_value = RunState(
            completed={}, running=[], turn_count=0, status="in_progress"
        )
        locks = Mock(spec=RunLocking)
        locks.lock.return_value = MagicMock()
        self.guard = IsolatedFlowFailureGuard(
            self.stepper, locator, replayer, self.appender, locks
        )
