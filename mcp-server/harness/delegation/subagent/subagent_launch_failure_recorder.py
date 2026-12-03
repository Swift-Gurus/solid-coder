"""Accepts a native launcher receipt only from its owning workflow run."""

from typing import Protocol

from harness.delegation.delegation_reading import DelegationReading
from harness.delegation.subagent.subagent_launch_failure import SubagentLaunchFailure
from harness.delegation.subagent.subagent_offer_storing import SubagentOfferStoring
from harness.flow.flow_validation_error_creating import FlowValidationErrorCreating
from harness.project_context import ProjectDirectoryReading
from harness.run.runs_base_dir_resolving import RunsBaseDirResolving

"""
solid-name: SubagentLaunchFailureRecording
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for recording explicit native dispatch feedback in the current owner's run.
"""


class SubagentLaunchFailureRecording(Protocol):
    def record(self, run_id: str, failures: list[SubagentLaunchFailure]) -> None: ...


"""
solid-name: SubagentLaunchFailureRecorder
solid-category: service
solid-spec: [SPEC-080]
solid-description: Validates native launch feedback against project and parent identity before applying it to a queued attempt.
"""


class SubagentLaunchFailureRecorder(SubagentLaunchFailureRecording):
    def __init__(
        self,
        root: RunsBaseDirResolving,
        project: ProjectDirectoryReading,
        records: DelegationReading,
        offers: SubagentOfferStoring,
        errors: FlowValidationErrorCreating,
    ) -> None:
        self._root = root
        self._project = project
        self._records = records
        self._offers = offers
        self._errors = errors

    def record(self, run_id: str, failures: list[SubagentLaunchFailure]) -> None:
        root = self._root.resolve()
        project = str(self._project.read().resolve())
        for failure in failures:
            record = self._records.by_token(root, failure.delegation_id)
            if (
                record is None
                or record.assignment.parent_run_id != run_id
                or record.assignment.project_identity != project
                or record.attempt.offered_at is None
            ):
                raise self._errors.create(
                    "Native launch failure does not match an offer owned by this workflow run"
                )
        for failure in failures:
            self._offers.reject_offer(
                root, run_id, failure.delegation_id, failure.reason
            )
