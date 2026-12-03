from os import getpid
from pathlib import Path
from time import sleep, time

from harness.delegation.assigned_start_call_builder import AssignedStartCallBuilder
from harness.delegation.delegation_database import DelegationDatabase
from harness.delegation.delegation_failure_handler import DelegationFailureHandler
from harness.delegation.delegation_journal_factory import DelegationJournalFactory
from harness.delegation.delegation_retry_policy import (
    DELEGATION_MAX_ATTEMPTS,
    DelegationRetryPolicy,
)
from harness.delegation.delegation_retry_resumer import DelegationRetryResumer
from harness.delegation.delegation_run_paths_factory import DelegationRunPathsFactory
from harness.delegation.session.configured_linked_session_runner import (
    ConfiguredLinkedSessionRunner,
)
from harness.delegation.session.detached_session_process_spawner import (
    DetachedSessionProcessSpawner,
)
from harness.delegation.session.detached_session_worker_launcher import (
    DetachedSessionWorkerLauncher,
)
from harness.delegation.session.fenced_session_worker import FencedSessionWorker
from harness.delegation.session.linked_session_backend_factory import (
    LinkedSessionBackendFactory,
)
from harness.delegation.session.linked_session_delivery import LinkedSessionDelivery
from harness.delegation.session.linked_session_prompt_builder import (
    LinkedSessionPromptBuilder,
)
from harness.delegation.session.session_lease_store import SessionLeaseStore
from harness.delegation.session.session_supervisor_loop import SessionSupervisorLoop
from harness.delegation.session.session_work_supervisor_factory import (
    SessionWorkSupervisorFactory,
)
from harness.project_context import ProjectDirectory
from harness.run.flow_run_orchestrator_factory import FlowRunOrchestratorFactory
from harness.run.runs_base_dir_resolver import RunsBaseDirResolver
from health.config.solid_coder_config_loader import SolidCoderConfigLoader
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
solid-name: SessionSupervisorProcessFactory
solid-category: factory
solid-spec: [SPEC-080]
solid-description: Creates project-bound session supervisors and leased workers.
"""


class SessionSupervisorProcessFactory:
    def __init__(self, plugin_root: Path, entry_point: Path) -> None:
        self._plugin_root = plugin_root
        self._entry_point = entry_point
        self._journal = DelegationJournalFactory().make()
        self._leases = SessionLeaseStore(DelegationDatabase(), time, 10)
        self._configuration = SolidCoderConfigLoader()

    def supervisor(self, root: Path, project: Path) -> SessionSupervisorLoop:
        project_reader = ProjectDirectory(path=project)
        limits = self._configuration.load(cwd=project).flow_engine
        runtime = FlowRunOrchestratorFactory(
            base_dir_resolver=RunsBaseDirResolver(lambda: root.parent),
            plugin_root=self._plugin_root,
            project_directory=project_reader,
            operation_registrations=[
                *SourceOperationRegistrationsFactory(project_reader).make(),
                *ReviewOperationRegistrationsFactory().make(project_reader),
            ],
        ).build()
        processes = DetachedSessionProcessSpawner(self._entry_point)
        retry = DelegationRetryPolicy(DELEGATION_MAX_ATTEMPTS)
        retries = DelegationRetryResumer(self._journal.retries, retry)
        supervisor = SessionWorkSupervisorFactory().make(
            work=self._journal.session_work,
            records=self._journal.records,
            reads=self._leases,
            writes=self._leases,
            scheduling=self._leases,
            launcher=DetachedSessionWorkerLauncher(processes),
            settlement=runtime,
            failures=DelegationFailureHandler(self._journal.failures, retries),
            retry=retry,
            paths=DelegationRunPathsFactory().make(),
            clock=time,
            live=processes.alive,
            capacity=limits.max_parallel_sessions,
        )
        return SessionSupervisorLoop(supervisor, sleep)

    def worker(self) -> FencedSessionWorker:
        backend = ConfiguredLinkedSessionRunner(
            self._configuration,
            LinkedSessionBackendFactory().make(
                McpConfigBuilder(
                    self._plugin_root, McpConfigProfile.GATE_FLOW, JsonSerializer()
                ).build
            ),
        )
        delivery = LinkedSessionDelivery(
            self._leases,
            AssignedStartCallBuilder(),
            LinkedSessionPromptBuilder(),
            backend,
            getpid,
        )
        return FencedSessionWorker(self._journal.records, self._leases, delivery)
