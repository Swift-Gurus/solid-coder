"""Registers a worker handoff before invoking its configured session transport."""

from collections.abc import Callable
from pathlib import Path

from harness.delegation.assigned_start_call_builder import AssignedStartCallBuilding
from harness.delegation.delegation_record import DelegationRecord
from harness.delegation.session.linked_session_prompt_builder import (
    LinkedSessionPromptBuilding,
)
from harness.delegation.session.linked_session_running import LinkedSessionRunning
from harness.delegation.session.session_lease import SessionLease
from harness.delegation.session.session_lease_writing import SessionLeaseWriting
from process.subprocess.subprocess_error import SubprocessError

"""
solid-name: LinkedSessionDelivery
solid-category: service
solid-spec: [SPEC-080]
solid-description: Records the worker's lease and process before transport and stores its receipt independently of workflow results.
"""


class LinkedSessionDelivery:
    def __init__(
        self,
        leases: SessionLeaseWriting,
        starts: AssignedStartCallBuilding,
        prompts: LinkedSessionPromptBuilding,
        backend: LinkedSessionRunning,
        process_id: Callable[[], int],
    ) -> None:
        self._leases = leases
        self._starts = starts
        self._prompts = prompts
        self._backend = backend
        self._process_id = process_id

    def deliver(
        self,
        root: Path,
        project: Path,
        record: DelegationRecord,
        lease: SessionLease,
    ) -> None:
        if not self._leases.register(root, lease.lease_id, self._process_id()):
            return
        try:
            prompt = self._prompts.build(self._starts.build(record))
            receipt = self._backend.run(project, record, prompt)
        except (
            OSError,
            RuntimeError,
            ValueError,
            SubprocessError,
            AssertionError,
        ) as error:
            receipt = f"Session transport did not complete: {error}"
        self._leases.finish(root, lease.lease_id, receipt)
