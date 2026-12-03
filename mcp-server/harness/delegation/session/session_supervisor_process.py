"""Runs the independent linked-session supervisor or a fenced worker."""

from __future__ import annotations

import argparse
import sys
from os import getpid
from pathlib import Path
from time import sleep, time

_MCP_SERVER = Path(__file__).resolve().parents[3]
_PLUGIN_ROOT = _MCP_SERVER.parent
_CONFIG = _MCP_SERVER / "health/config"
for directory in (_MCP_SERVER, _CONFIG):
    if str(directory) not in sys.path:
        sys.path.insert(0, str(directory))

from harness.delegation.assigned_start_call_builder import AssignedStartCallBuilder
from harness.delegation.delegation_attempt_policy import (
    DELEGATION_MAX_ATTEMPTS,
    DelegationAttemptPolicy,
)
from harness.delegation.delegation_database import DelegationDatabase
from harness.delegation.delegation_journal_factory import DelegationJournalFactory
from harness.delegation.delegation_run_paths import DelegationRunPaths
from harness.delegation.session.configured_linked_session_runner import (
    ConfiguredLinkedSessionRunner,
)
from harness.delegation.session.detached_session_process_spawner import (
    DetachedSessionProcessSpawner,
)
from harness.delegation.session.detached_session_worker_launcher import (
    DetachedSessionWorkerLauncher,
)
from harness.delegation.session.linked_session_delivery import LinkedSessionDelivery
from harness.delegation.session.linked_session_prompt_builder import (
    LinkedSessionPromptBuilder,
)
from harness.delegation.session.session_lease_store import SessionLeaseStore
from harness.delegation.session.session_supervisor_loop import SessionSupervisorLoop
from harness.delegation.session.session_work_supervisor import SessionWorkSupervisor
from harness.project_context import ProjectDirectory
from harness.run.flow_run_orchestrator_factory import FlowRunOrchestratorFactory
from harness.run.runs_base_dir_resolver import RunsBaseDirResolver
from health.config.solid_coder_config_loader import SolidCoderConfigLoader
from hooks.support.hook_utils import solid_coder_project_dir
from mcp_config_builder import McpConfigBuilder
from mcp_config_profile import McpConfigProfile
from review.review_operation_registrations_factory import (
    ReviewOperationRegistrationsFactory,
)
from serialization.json_serializer import JsonSerializer
from source.source_operation_registrations_factory import (
    SourceOperationRegistrationsFactory,
)

"""
solid-name: SessionSupervisorProcess
solid-category: service
solid-spec: [SPEC-080]
solid-description: Composes a project-bound supervisor or a single fenced worker in an independent process.
"""


class SessionSupervisorProcess:
    def __init__(self, root: Path, project: Path) -> None:
        self._root = root.resolve()
        self._project = project.resolve()
        if self._root != (solid_coder_project_dir(self._project) / "runs").resolve():
            raise ValueError(
                "Session process project does not own the supplied run directory"
            )
        self._journal = DelegationJournalFactory().make()
        self._leases = SessionLeaseStore(DelegationDatabase(), time, 10)
        self._configuration = SolidCoderConfigLoader()

    def supervise(self) -> None:
        project_reader = ProjectDirectory(path=self._project)
        limits = self._configuration.load(cwd=self._project).flow_engine
        runtime = FlowRunOrchestratorFactory(
            base_dir_resolver=RunsBaseDirResolver(lambda: self._root.parent),
            plugin_root=_PLUGIN_ROOT,
            project_directory=project_reader,
            operation_registrations=[
                *SourceOperationRegistrationsFactory(project_reader).make(),
                *ReviewOperationRegistrationsFactory().make(project_reader),
            ],
        ).build()
        processes = DetachedSessionProcessSpawner(Path(__file__).resolve())
        supervisor = SessionWorkSupervisor(
            self._journal,
            self._leases,
            self._leases,
            self._leases,
            DetachedSessionWorkerLauncher(processes),
            runtime,
            self._journal,
            DelegationAttemptPolicy(time, 300, DELEGATION_MAX_ATTEMPTS),
            DelegationRunPaths(),
            time,
            processes.alive,
            limits.max_parallel_sessions,
        )
        SessionSupervisorLoop(supervisor, sleep).run(self._root, self._project)

    def work(self, delegation_id: str, lease_id: str) -> None:
        record = self._journal.by_token(self._root, delegation_id)
        lease = self._leases.latest(self._root, delegation_id)
        if (
            record is None
            or lease is None
            or lease.lease_id != lease_id
            or record.assignment.project_identity != str(self._project)
        ):
            return
        backend = ConfiguredLinkedSessionRunner(
            self._configuration,
            McpConfigBuilder(
                _PLUGIN_ROOT, McpConfigProfile.GATE_FLOW, JsonSerializer()
            ),
        )
        LinkedSessionDelivery(
            self._leases,
            AssignedStartCallBuilder(),
            LinkedSessionPromptBuilder(),
            backend,
            getpid,
        ).deliver(self._root, self._project, record, lease)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("project", type=Path)
    action = parser.add_subparsers(dest="role", required=True)
    action.add_parser("supervise")
    worker = action.add_parser("work")
    worker.add_argument("delegation_id")
    worker.add_argument("lease_id")
    request = parser.parse_args()
    runtime = SessionSupervisorProcess(request.root, request.project)
    if request.role == "supervise":
        runtime.supervise()
    else:
        runtime.work(request.delegation_id, request.lease_id)
