"""Associates the active driver with the isolated owners it advances."""

from pathlib import Path

from harness.delegation.delegation_admission_storing import DelegationAdmissionStoring
from harness.delegation.delegation_driver_store import DelegationDriverRecording
from harness.delegation.delegation_record import DelegationRecord
from harness.delegation.delegation_state_reader import DelegationStateReading
from harness.delegation.workflow_invocation import WorkflowInvocation
from harness.run.active_run_location import ActiveRunLocation


class SessionTrackingDelegationAdmission(DelegationAdmissionStoring):
    """
    solid-name: SessionTrackingDelegationAdmission
    solid-category: service
    solid-spec: [SPEC-080]
    solid-description: Tracks driver sessions for isolated delegation admission.
    """

    def __init__(
        self,
        wrapped: DelegationAdmissionStoring,
        drivers: DelegationDriverRecording,
        delegations: DelegationStateReading,
    ) -> None:
        self._wrapped = wrapped
        self._drivers = drivers
        self._delegations = delegations

    def admit(
        self,
        root: Path,
        project_identity: str,
        owner: ActiveRunLocation,
        coordinates: list[str],
        invocations: list[WorkflowInvocation],
    ) -> list[DelegationRecord]:
        if owner.run_dir.parent.resolve() != root.resolve() and (
            invocations or self._delegations.read(owner.run_id).outstanding
        ):
            self._drivers.record(owner.run_id)
        return self._wrapped.admit(
            root, project_identity, owner, coordinates, invocations
        )
