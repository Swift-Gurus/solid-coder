"""Composes the detached linked-session test harness."""

from pathlib import Path

from parallel_delegation.delegation_test_poll import DelegationTestPoll
from parallel_delegation.detached_session_fixture import DetachedSessionFixture
from parallel_delegation.detached_supervisor_control import DetachedSupervisorControl
from parallel_delegation.detached_worker_control import DetachedWorkerControl
from parallel_delegation.detached_worker_installation import DetachedWorkerInstallation
from parallel_delegation.detached_worker_progress import DetachedWorkerProgress
from parallel_delegation.linked_delegation_case_factory import (
    LinkedDelegationCaseFactory,
)
from pytest import MonkeyPatch

"""
solid-name: DetachedSessionFixtureFactory
solid-category: factory
solid-spec: [SPEC-080]
solid-description: Builds a controllable linked-session scenario for detached worker verification.
"""


class DetachedSessionFixtureFactory:
    def make(
        self,
        home: Path,
        environment: MonkeyPatch,
        *,
        limit: int = 2,
        nested: bool = False,
        native_inner: bool = False,
        parallel_group: bool = False,
    ) -> DetachedSessionFixture:
        case = LinkedDelegationCaseFactory().make(
            home / "project",
            isolated=True,
            selector="subagent" if native_inner else "session",
            parallel_group=parallel_group,
            nested=nested,
        )
        control = DetachedWorkerInstallation().install(
            home, case.project.root, case.project.prepared, limit, environment
        )
        poll = DelegationTestPoll()
        return DetachedSessionFixture(
            case=case,
            workers=DetachedWorkerControl(control),
            progress=DetachedWorkerProgress(control, poll),
            supervisor=DetachedSupervisorControl(case.root, poll),
        )
