from pathlib import Path

from harness.delegation.delegation_admission_storing import DelegationAdmissionStoring
from harness.delegation.delegation_driver_adoption import DelegationDriverAdopting
from harness.delegation.delegation_record import DelegationRecord
from harness.delegation.workflow_invocation import WorkflowInvocation
from harness.run.active_run_location import ActiveRunLocation

"""
solid-name: SessionTrackingDelegationAdmission
solid-category: decorator
solid-spec: [SPEC-080]
solid-description: Tracks the current driver when an isolated workflow admits delegated work.
"""


class SessionTrackingDelegationAdmission(DelegationAdmissionStoring):
    def __init__(
        self,
        wrapped: DelegationAdmissionStoring,
        drivers: DelegationDriverAdopting,
    ) -> None:
        self._wrapped = wrapped
        self._drivers = drivers

    def admit(
        self,
        root: Path,
        project_identity: str,
        owner: ActiveRunLocation,
        coordinates: list[str],
        invocations: list[WorkflowInvocation],
    ) -> list[DelegationRecord]:
        self._drivers.adopt(owner, bool(invocations))
        return self._wrapped.admit(
            root, project_identity, owner, coordinates, invocations
        )
