"""Checks the response schema shown to models in bundled review workflows."""

import unittest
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
from review.review_operation_registrations_factory import (
    ReviewOperationRegistrationsFactory,
)
from source.source_operation_registrations_factory import (
    SourceOperationRegistrationsFactory,
)

from testSupport.workflows.review.validation.rule_prompt_schema_reader import (
    RulePromptSchemaReader,
)

"""
solid-name: TestBundledReviewOutputDescriptions
solid-category: integration-test
solid-spec: [SPEC-079]
solid-description: Verifies every model-authored property in resolved response schemas has a description, including referenced schemas and generated rule output contracts.
"""


class TestBundledReviewOutputDescriptions(unittest.TestCase):
    def setUp(self) -> None:
        self.workflows = Path(__file__).resolve().parents[3] / "workflows"
        project_directory = ProjectDirectory(path=self.workflows.parent)
        operation_registry = OperationRegistry(
            registrations=[
                *CollectionOperationRegistrationsFactory().make(),
                *ReviewOperationRegistrationsFactory().make(project_directory),
                *SourceOperationRegistrationsFactory(project_directory).make(),
            ],
            name_validator=LogicalOperationNameValidator(),
            error_factory=FlowValidationErrorFactory(),
        )
        self.loader = (
            FlowEngineAssemblyFactory()
            .build(operation_registry=operation_registry)
            .flow_loader
        )
        self.reader = RulePromptSchemaReader()

    def test_resolved_model_outputs_describe_every_property(self) -> None:
        bundled_paths = set(self.workflows.rglob("workflow.yaml"))
        unit_testing = self.workflows / "review/rules/unit-testing"
        fragments = set(unit_testing.glob("test-*/workflow.yaml"))
        self.assertTrue(fragments)
        for path in sorted(bundled_paths - fragments):
            with self.subTest(workflow=path.relative_to(self.workflows)):
                workflow = self.loader.load(str(path), [str(self.workflows)])
                if path == unit_testing / "workflow.yaml":
                    self.assertLessEqual(
                        fragments, {Path(source) for source in workflow.sources}
                    )
                for step in workflow.steps:
                    if (
                        step.type not in {"agent", "metric", "exception"}
                        or step.metric_calculation is not None
                    ):
                        continue
                    with self.subTest(step=step.id):
                        _, descriptions = self.reader.read(step.prompt)
                        self.assertTrue(descriptions)
                        self.assertEqual(
                            [
                                name
                                for name, value in descriptions.items()
                                if not value.strip()
                            ],
                            [],
                        )

    def test_model_metric_prompt_explains_view_model_injection_styles(self) -> None:
        workflow = self.loader.load(
            str(self.workflows / "review/rules/swiftui/workflow.yaml"),
            [str(self.workflows)],
        )
        metric = next(
            step for step in workflow.steps if step.id == "vm_injection_style"
        )
        _, descriptions = self.reader.read(metric.prompt)

        description = descriptions["value"]
        self.assertIn("protocol:", description)
        self.assertIn("concrete:", description)
        self.assertIn("none: the view has no ViewModel dependency", description)
        self.assertIn("with a generic constraint", description)
        self.assertIn("without the required generic constraint", description)
