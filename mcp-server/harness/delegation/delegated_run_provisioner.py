"""Completes or reopens the filesystem provisioning of a reserved child run."""

from pathlib import Path
from typing import Protocol

from harness.delegation.delegation_record import DelegationRecord
from harness.flow.flow_loading import FlowLoading
from harness.flow.flow_submission_format import FlowSubmissionFormat
from harness.models import FlowDef
from harness.run.active_run_location import ActiveRunLocation
from harness.run.event_replayer import EventParsing
from harness.run.run_directory_scaffolding import RunDirectoryScaffolding
from harness.run.run_metadata import RunMetadata
from harness.run.run_metadata_persisting import RunMetadataPersisting
from harness.run.run_started_event_logging import RunStartedEventLogging

"""
solid-name: DelegatedRunProvisioning
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for preparing or reopening a reserved child at its existing run location.
"""


class DelegatedRunProvisioning(Protocol):
    def provision(
        self,
        location: ActiveRunLocation,
        record: DelegationRecord,
        search_paths: list[str],
    ) -> FlowDef: ...


"""
solid-name: DelegatedRunProvisioner
solid-category: service
solid-spec: [SPEC-080]
solid-description: Creates or restores ordinary run files at the filesystem location already assigned to a linked child.
"""


class DelegatedRunProvisioner(DelegatedRunProvisioning):
    def __init__(
        self,
        loader: FlowLoading,
        scaffolder: RunDirectoryScaffolding,
        metadata: RunMetadataPersisting,
        parser: EventParsing,
        start_events: RunStartedEventLogging,
        submission_format: FlowSubmissionFormat,
    ) -> None:
        self._loader = loader
        self._scaffolder = scaffolder
        self._metadata = metadata
        self._parser = parser
        self._start_events = start_events
        self._submission_format = submission_format

    def provision(
        self,
        location: ActiveRunLocation,
        record: DelegationRecord,
        search_paths: list[str],
    ) -> FlowDef:
        events_path = Path(location.events_path)
        events = (
            self._parser.parse(events_path.read_text().splitlines())
            if events_path.is_file()
            else []
        )
        if any(event.get("event") == "run_started" for event in events):
            return self._loader.load(location.workflow_path, [])
        assignment = record.assignment
        if Path(location.workflow_path).is_file():
            flow = self._loader.load(location.workflow_path, [])
        else:
            flow = self._loader.load(
                assignment.invocation.target.source_path, search_paths
            )
            self._scaffolder.scaffold(
                location.run_dir.parent, location.run_dir.name, flow
            )
        self._metadata.write(
            location.run_dir,
            RunMetadata(
                params=assignment.invocation.params,
                submission_format=self._submission_format,
                parent_run_id=assignment.parent_run_id,
                delegation_id=record.attempt.delegation_id,
                assignment_id=assignment.assignment_id,
            ),
        )
        self._start_events.record(
            location.events_path,
            location.run_id,
            flow.name,
            delegation_id=record.attempt.delegation_id,
        )
        return flow
