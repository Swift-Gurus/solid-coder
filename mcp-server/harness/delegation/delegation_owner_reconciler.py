"""Identifies an open workflow owner's attempts and applies its deadline."""

from collections.abc import Callable
from pathlib import Path
from typing import Protocol

from harness.delegation.delegation_expansions_reading import DelegationExpansionsReading
from harness.delegation.delegation_owner_closing import DelegationOwnerClosing
from harness.delegation.delegation_owner_closure import DelegationOwnerClosure
from harness.delegation.delegation_reading import DelegationReading
from harness.delegation.delegation_record import DelegationRecord
from harness.run.event_replaying import EventReplaying

"""
solid-name: DelegationOwnerReconciling
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for reconciling owner deadlines before settling linked workflow attempts.
"""


class DelegationOwnerReconciling(Protocol):
    def pending(
        self, root: Path, run_id: str, events_path: str, may_delegate: bool
    ) -> list[DelegationRecord] | None: ...


"""
solid-name: DelegationOwnerReconciler
solid-category: service
solid-spec: [SPEC-080]
solid-description: Resolves attempts to settle while enforcing the deadline of the owning workflow.
"""


class DelegationOwnerReconciler(DelegationOwnerReconciling):
    def __init__(
        self,
        reader: DelegationReading,
        expansions: DelegationExpansionsReading,
        closures: DelegationOwnerClosing,
        replay: EventReplaying,
        clock: Callable[[], float],
        timeout: float,
    ) -> None:
        self._reader = reader
        self._expansions = expansions
        self._closures = closures
        self._replay = replay
        self._clock = clock
        self._parent_timeout = timeout

    def pending(
        self, root: Path, run_id: str, events_path: str, may_delegate: bool
    ) -> list[DelegationRecord] | None:
        records = self._reader.owned_by(root, run_id)
        if (not records and not may_delegate) or self._expansions.closure(
            root, run_id
        ) is not None:
            return None
        state = self._replay.replay(events_path)
        if state.status != "in_progress":
            return None
        if (
            state.started_at is not None
            and self._clock() >= state.started_at + self._parent_timeout
        ):
            self._closures.close_owner(
                root,
                run_id,
                DelegationOwnerClosure("timed_out", "Parent workflow deadline elapsed"),
            )
            return None
        return records
