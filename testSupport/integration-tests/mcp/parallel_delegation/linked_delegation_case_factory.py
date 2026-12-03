import shutil
from pathlib import Path

from harness.run.event_replayer import EventParser
from hooks.support.hook_utils import solid_coder_project_dir
from parallel_delegation.linked_child_execution import LinkedChildExecution
from parallel_delegation.linked_delegation_case import LinkedDelegationCase
from parallel_delegation.linked_flow_process import LinkedFlowProcess
from parallel_delegation.linked_parent_directories import LinkedParentDirectories
from parallel_delegation.linked_parent_execution import LinkedParentExecution
from parallel_delegation.linked_project_configuration import LinkedProjectConfiguration
from parallel_delegation.project_fixture import DelegationProjectFixture

from testSupport.harness.workflow.event_reader import FlowRunEventReader

"""
solid-name: LinkedDelegationCaseFactory
solid-category: factory
solid-spec: [SPEC-080]
solid-description: Builds isolated test scenarios for linked workflow processes.
"""


class LinkedDelegationCaseFactory:
    def make(
        self,
        project: Path,
        *,
        isolated: bool,
        selector: str | None = "subagent",
        parallel_group: bool = False,
        worker_setting: str | None = "session",
        nested: bool = False,
        host: dict | None = None,
    ) -> LinkedDelegationCase:
        prepared = DelegationProjectFixture(
            project,
            selector,
            parallel_group=parallel_group,
            batch=True,
            batch_label="{{item.label}}",
            nested=nested,
        )
        LinkedProjectConfiguration().configure(project, worker_setting)
        shutil.move(project / "workflows", project / ".solid-coder/workflows")
        parent = LinkedFlowProcess(project, "parent", host)
        root = solid_coder_project_dir(project) / "runs"
        return LinkedDelegationCase(
            project=prepared,
            parent=parent,
            root=root,
            execution=LinkedParentExecution(
                parent.call, prepared.prepared, isolated, parallel_group=parallel_group
            ),
            children=LinkedChildExecution(LinkedFlowProcess(project, "worker").call),
            locations=LinkedParentDirectories(root, isolated),
            events=FlowRunEventReader(EventParser()),
        )
