"""Rebuilds immediate-owner delegation audit artifacts from durable records."""

from pathlib import Path
from typing import Protocol

from harness.delegation.delegation_record import DelegationRecord
from harness.delegation.delegation_run_paths import DelegationRunPaths
from harness.run.active_run_location import ActiveRunLocation
from harness.run.event_appender import EventAppending
from harness.run.event_replayer import EventParsing
from harness.workflow.workflow_result_envelope_serializing import (
    WorkflowResultEnvelopeSerializing,
)

"""
solid-name: DelegationAuditProjecting
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for projecting assignment and attempt history into the owning run's audit files.
"""


class DelegationAuditProjecting(Protocol):
    def project(
        self,
        owner: ActiveRunLocation,
        root: Path,
        project: Path,
        records: list[DelegationRecord],
    ) -> None: ...


"""
solid-name: DelegationAuditProjector
solid-category: service
solid-spec: [SPEC-080]
solid-description: Rebuilds missing per-attempt log directories and parent audit events from the canonical journal.
"""


class DelegationAuditProjector(DelegationAuditProjecting):
    def __init__(
        self,
        paths: DelegationRunPaths,
        events: EventAppending,
        parser: EventParsing,
        serializer: WorkflowResultEnvelopeSerializing,
    ) -> None:
        self._paths = paths
        self._events = events
        self._parser = parser
        self._serializer = serializer

    def project(
        self,
        owner: ActiveRunLocation,
        root: Path,
        project: Path,
        records: list[DelegationRecord],
    ) -> None:
        events = self._parser.parse(Path(owner.events_path).read_text().splitlines())
        projected = {
            (event.get("event"), event.get("delegation_id"))
            for event in events
            if event.get("delegation_id") is not None
        }
        for record in records:
            path = self._paths.child(root, record, project)
            path.mkdir(parents=True, exist_ok=True)
            attempt = record.attempt
            assignment = record.assignment
            invocation = assignment.invocation
            payload = {
                "run_id": owner.run_id,
                "assignment_id": assignment.assignment_id,
                "delegation_id": attempt.delegation_id,
                "child_run_id": attempt.child_run_id,
                "attempt": attempt.generation,
                "instance_id": invocation.instance_id,
                "include": invocation.include_coordinate,
                "flow": invocation.flow,
                "worker_mode": invocation.worker_mode.value,
                "log_dir": str(path.relative_to(owner.run_dir.resolve())),
            }
            if ("delegation_admitted", attempt.delegation_id) not in projected:
                self._events.append(owner.events_path, "delegation_admitted", payload)
            if (
                attempt.offered_at is not None
                and ("delegation_offered", attempt.delegation_id) not in projected
            ):
                self._events.append(
                    owner.events_path,
                    "delegation_offered",
                    {**payload, "offered_at": attempt.offered_at},
                )
            if (
                attempt.status in {"failed", "accepted", "skipped", "cancelled"}
                and (f"delegation_{attempt.status}", attempt.delegation_id)
                not in projected
            ):
                self._events.append(
                    owner.events_path,
                    f"delegation_{attempt.status}",
                    {
                        **payload,
                        **(
                            {"reason": attempt.failure}
                            if attempt.failure is not None
                            else {}
                        ),
                        **(
                            {"result": self._serializer.serialize(attempt.result)}
                            if attempt.result is not None
                            else {}
                        ),
                    },
                )
