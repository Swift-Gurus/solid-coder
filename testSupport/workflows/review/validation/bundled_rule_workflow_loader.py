"""Loads bundled rule workflow definitions from the plugin."""

from pathlib import Path

from harness.collection.collection_operation_registrations_factory import (
    CollectionOperationRegistrationsFactory,
)
from harness.flow.flow_validation_error_factory import FlowValidationErrorFactory
from harness.flow_engine_assembly_factory import FlowEngineAssemblyFactory
from harness.operation.logical_operation_name_validator import (
    LogicalOperationNameValidator,
)
from harness.operation.operation_registry import OperationRegistry
from harness.project_context import ProjectDirectory
from source.source_operation_registrations_factory import (
    SourceOperationRegistrationsFactory,
)

from testSupport.workflows.review.validation.rule_workflow_loading import (
    RuleWorkflowLoading,
)

"""
solid-name: BundledRuleWorkflowLoader
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Loads the typed definition of a bundled rule workflow with the collection and source operations registered for a project.
"""


class BundledRuleWorkflowLoader(RuleWorkflowLoading):
    def __init__(self, plugin_root: Path, project_directory: ProjectDirectory) -> None:
        self._plugin_root = plugin_root
        self._project_directory = project_directory

    def load(self, workflow_id: str):
        operation_registry = OperationRegistry(
            registrations=[
                *CollectionOperationRegistrationsFactory().make(),
                *SourceOperationRegistrationsFactory(
                    project_directory=self._project_directory,
                ).make(),
            ],
            name_validator=LogicalOperationNameValidator(),
            error_factory=FlowValidationErrorFactory(),
        )
        return (
            FlowEngineAssemblyFactory()
            .build(operation_registry=operation_registry)
            .flow_loader.load(
                self._plugin_root
                / "workflows"
                / "review"
                / "rules"
                / workflow_id
                / "workflow.yaml",
                [str(self._plugin_root / "workflows")],
            )
        )
