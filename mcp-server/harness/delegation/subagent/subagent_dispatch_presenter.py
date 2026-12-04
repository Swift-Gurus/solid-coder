"""Reserves and presents dispatchable native subagent instructions."""

from collections.abc import Callable
from pathlib import Path
from typing import Protocol

from harness.delegation.assigned_start_call_builder import AssignedStartCallBuilding
from harness.delegation.delegation_record import DelegationRecord
from harness.delegation.delegation_start_call import DelegationStartCall
from harness.delegation.subagent.subagent_host_capability import SubagentHostCapability
from harness.delegation.subagent.subagent_offer_storing import SubagentOfferStoring
from harness.delegation.worker_mode import WorkerMode

"""
solid-name: SubagentDispatchPresenting
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for presenting native offers within the current host's reported capacity.
"""


class SubagentDispatchPresenting(Protocol):
    def present(
        self,
        root: Path,
        run_id: str,
        records: list[DelegationRecord],
    ) -> list[DelegationStartCall]: ...


"""
solid-name: SubagentDispatchPresenter
solid-category: service
solid-spec: [SPEC-080]
solid-description: Issues durable native offers or records explicit unavailability for the affected invocations.
"""


class SubagentDispatchPresenter(SubagentDispatchPresenting):
    def __init__(
        self,
        capabilities: Callable[[], SubagentHostCapability],
        offers: SubagentOfferStoring,
        starts: AssignedStartCallBuilding,
    ) -> None:
        self._capabilities = capabilities
        self._offers = offers
        self._starts = starts

    def present(
        self,
        root: Path,
        run_id: str,
        records: list[DelegationRecord],
    ) -> list[DelegationStartCall]:
        queued = [
            record
            for record in records
            if record.assignment.invocation.worker_mode is WorkerMode.SUBAGENT
            and record.attempt.status == "queued"
        ]
        if not queued:
            return []
        host = self._capabilities()
        if host.available is False:
            for record in queued:
                self._offers.reject_offer(
                    root,
                    run_id,
                    record.attempt.delegation_id,
                    "The driver does not expose native subagent launch capability",
                    require_offer=False,
                )
            return []
        return [
            self._starts.build(record)
            for record in self._offers.offer(root, run_id, host.max_subagents)
        ]
