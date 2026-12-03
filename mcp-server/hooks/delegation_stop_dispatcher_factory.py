"""Composes the ownership guard at the outer Stop dispatch boundary."""

from delegation_stop_dispatcher import DelegationStopDispatcher, StopDispatching
from harness.delegation.delegation_attempt_state_projector import (
    DelegationAttemptStateProjector,
)
from harness.delegation.delegation_database import DelegationDatabase
from harness.delegation.delegation_driver_store import DelegationDriverStore
from harness.delegation.delegation_journal_factory import DelegationJournalFactory
from harness.delegation.delegation_retry_policy import (
    DELEGATION_MAX_ATTEMPTS,
    DelegationRetryPolicy,
)
from harness.delegation.delegation_run_paths_factory import DelegationRunPathsFactory
from harness.delegation.delegation_state_reader import DelegationStateReader
from harness.delegation.linked_run_lookup import LinkedRunLookup
from harness.project_context import McpRequestContextProjectDirectoryReader
from harness.run.active_run_location_assembler import ActiveRunLocationAssembler
from harness.run.active_run_locator import ActiveRunLocator
from harness.run.active_run_pointer_store import ActiveRunPointerStore
from harness.run.runs_base_dir_resolver import RunsBaseDirResolver
from harness.session.session_scoped_active_path_resolver import (
    SessionScopedActivePathResolver,
)
from harness.session.static_session_id_reader import StaticSessionIdReader
from hooks.support.hook_utils import solid_coder_project_dir
from session.project_context import (
    DEFAULT_SESSION_ROOT,
    SessionProjectContextPathResolver,
    SessionProjectDirectoryReader,
)

"""
solid-name: DelegationStopDispatcherFactory
solid-category: factory
solid-spec: [SPEC-080]
solid-description: Provides process-independent Stop enforcement for normal, isolated, and linked workflow owners.
"""


class DelegationStopDispatcherFactory:
    def make(
        self, session_id: str, run_id: str | None, delegate: StopDispatching
    ) -> DelegationStopDispatcher:
        session = StaticSessionIdReader(session_id)
        project = McpRequestContextProjectDirectoryReader(
            session_reader=session,
            session_project_directory=SessionProjectDirectoryReader(
                SessionProjectContextPathResolver(DEFAULT_SESSION_ROOT)
            ),
        )
        root = RunsBaseDirResolver(lambda: solid_coder_project_dir(project.read()))
        journal = DelegationJournalFactory().make()
        locator = ActiveRunLocator(
            base_dir_resolver=root,
            active_run=ActiveRunPointerStore(
                path_resolver=SessionScopedActivePathResolver(session)
            ),
            locations=ActiveRunLocationAssembler(),
            linked_runs=LinkedRunLookup(
                journal.records, DelegationRunPathsFactory().make(), project
            ),
        )
        return DelegationStopDispatcher(
            delegate,
            locator,
            DelegationStateReader(
                root,
                journal.records,
                journal.owner_state,
                DelegationAttemptStateProjector(
                    DelegationRetryPolicy(DELEGATION_MAX_ATTEMPTS)
                ),
            ),
            DelegationDriverStore(root, DelegationDatabase(), session),
            run_id,
        )
