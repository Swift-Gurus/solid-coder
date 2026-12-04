"""Defines the durable admission operation for prepared delegation invocations."""

from pathlib import Path
from typing import Protocol

from harness.delegation.delegation_record import DelegationRecord
from harness.delegation.workflow_invocation import WorkflowInvocation
from harness.run.active_run_location import ActiveRunLocation

"""
solid-name: DelegationAdmissionStoring
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for recording one completed expansion and all its admitted invocations before handoff.
"""


class DelegationAdmissionStoring(Protocol):
    def admit(
        self,
        root: Path,
        project_identity: str,
        owner: ActiveRunLocation,
        coordinates: list[str],
        invocations: list[WorkflowInvocation],
    ) -> list[DelegationRecord]: ...
