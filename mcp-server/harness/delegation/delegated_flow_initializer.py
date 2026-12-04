from harness.delegation.delegated_flow_initializing import DelegatedFlowInitializing
from harness.delegation.delegated_run_provisioner import DelegatedRunProvisioning
from harness.delegation.delegation_ancestry import DelegationAncestry
from harness.delegation.delegation_reading import DelegationReading
from harness.delegation.delegation_record import DelegationRecord
from harness.delegation.delegation_run_paths import DelegationRunPathResolving
from harness.delegation.persistence.delegation_start_writer import (
    DelegationStartWriting,
)
from harness.delegation.worker_mode import WorkerMode
from harness.environment.startup_context_resolving import StartupContextResolving
from harness.flow.flow_init import FlowInit
from harness.flow.flow_validation_error_creating import FlowValidationErrorCreating
from harness.project_context import ProjectDirectoryReading
from harness.run.active_run_location_assembling import ActiveRunLocationAssembling
from harness.run.event_replayer import EventParsing
from harness.storage.run_locking import RunLocking

"""
solid-name: DelegatedFlowInitializer
solid-category: service
solid-spec: [SPEC-080]
solid-description: Validates linked start identity and fences provisioning of the reserved child run.
"""


class DelegatedFlowInitializer(DelegatedFlowInitializing):
    def __init__(
        self,
        startup: StartupContextResolving,
        project: ProjectDirectoryReading,
        reader: DelegationReading,
        transitions: DelegationStartWriting,
        paths: DelegationRunPathResolving,
        locations: ActiveRunLocationAssembling,
        locks: RunLocking,
        provisioner: DelegatedRunProvisioning,
        ancestry: DelegationAncestry,
        parser: EventParsing,
        errors: FlowValidationErrorCreating,
    ) -> None:
        self._startup = startup
        self._project = project
        self._reader = reader
        self._transitions = transitions
        self._paths = paths
        self._locations = locations
        self._locks = locks
        self._provisioner = provisioner
        self._ancestry = ancestry
        self._parser = parser
        self._errors = errors

    def initialize(
        self,
        flow: str,
        delegation_id: str,
        isolated: bool,
        params: dict | None,
    ) -> FlowInit:
        if not isolated or params is not None:
            raise self._errors.create(
                "Delegated starts require isolated=true and server-bound parameters"
            )
        startup = self._startup.resolve()
        record = self._reader.by_token(startup.base_dir, delegation_id)
        if record is None:
            raise self._errors.create("Delegation is unknown in the current project")
        assignment = record.assignment
        if (
            assignment.invocation.worker_mode is WorkerMode.SUBAGENT
            and record.attempt.offered_at is None
        ):
            raise self._errors.create("Native subagent assignment has not been offered")
        if flow != assignment.invocation.flow:
            raise self._errors.create("Workflow does not match the issued delegation")
        project = self._project.read()
        owner = self._paths.owner(startup.base_dir, record, project)
        events = self._parser.parse((owner / "events.jsonl").read_text().splitlines())
        if not any(
            event.get("event") == "run_started"
            and event.get("run_id") == assignment.parent_run_id
            for event in events
        ):
            raise self._errors.create(
                "Delegation does not belong to the recorded parent run"
            )
        directory = self._paths.child(startup.base_dir, record, project)
        location = self._locations.assemble(
            record.attempt.child_run_id, directory.parent, directory
        )
        self._require_active(record)
        directory.mkdir(parents=True, exist_ok=True)
        with self._locks.lock(directory / ".provision.lock"):
            self._require_active(self._reader.by_token(startup.base_dir, delegation_id))
            with self._ancestry.scope(assignment.invocation.target):
                flow_def = self._provisioner.provision(
                    location, record, startup.search_paths
                )
            if not self._transitions.started(startup.base_dir, delegation_id):
                raise self._errors.create("Delegation attempt is closed")
        return FlowInit(
            location=location,
            effective_base_dir=location.base_dir,
            flow_def=flow_def,
            bound_params=assignment.invocation.params,
        )

    def _require_active(self, record: DelegationRecord | None) -> None:
        if record is None or not record.attempt.in_flight:
            raise self._errors.create("Delegation attempt is closed")
