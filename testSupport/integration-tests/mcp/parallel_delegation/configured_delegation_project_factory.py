"""Builds the isolated project for a configured delegation run."""

from collections.abc import Callable
from pathlib import Path
from unittest.mock import patch

from hooks.support.hook_utils import solid_coder_project_dir
from parallel_delegation.configured_delegation_fanout_workflow import (
    ConfiguredDelegationFanoutWorkflow,
)
from parallel_delegation.configured_delegation_leaf_workflow import (
    ConfiguredDelegationLeafWorkflow,
)
from parallel_delegation.configured_delegation_project import (
    ConfiguredDelegationProject,
)
from parallel_delegation.configured_delegation_task import ConfiguredDelegationTask
from parallel_delegation.configured_delegation_workflow_definitions import (
    ConfiguredDelegationWorkflowDefinitions,
)
from parallel_delegation.configured_workflow_package_writer import (
    ConfiguredWorkflowPackageWriter,
)
from parallel_delegation.linked_flow_process import LinkedFlowProcess

from testSupport.harness.principle.models import ModelProfile

"""
solid-name: ConfiguredDelegationProjectFactory
solid-category: factory
solid-spec: [SPEC-080]
solid-description: Builds an isolated workspace for driving configured native and detached workflows.
"""


class ConfiguredDelegationProjectFactory:
    def __init__(self, configure: Callable[[Path, ModelProfile], None]) -> None:
        self._configure = configure

    def make(
        self, workspace: Path, profile: ModelProfile, mode: str
    ) -> ConfiguredDelegationProject:
        project = workspace / "project"
        state_home = workspace / "state"
        state_home.mkdir()
        environment = {
            "HOME": str(state_home),
            "CLAUDE_PROJECT_DIR": str(project),
        }
        with patch.dict("os.environ", environment):
            runs = solid_coder_project_dir(project) / "runs"
        control = workspace / "child-rendezvous"
        control.mkdir()
        task = ConfiguredDelegationTask().make
        definitions = ConfiguredDelegationWorkflowDefinitions(
            task,
            ConfiguredDelegationLeafWorkflow(control, task).make,
            ConfiguredDelegationFanoutWorkflow(task).make,
        ).for_mode(mode)
        packages = ConfiguredWorkflowPackageWriter(project)
        for flow, steps in definitions.items():
            packages.write(flow, steps)
        self._configure(project, profile)
        return ConfiguredDelegationProject(
            project,
            runs,
            environment,
            LinkedFlowProcess(project, "live-delegation", environment=environment),
        )
