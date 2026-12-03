"""Assembles durable workflow persistence collaborators."""

from harness.condition.condition_field_rewriter import ConditionFieldRewriter
from harness.condition.condition_serializer_factory import make_condition_serializer
from harness.rule.rule_step_snapshot_rewriter import RuleStepSnapshotRewriter
from harness.serialization.safe_yaml_dumper import SafeYamlDumper
from harness.step.operation_step_snapshot_rewriter import OperationStepSnapshotRewriter
from harness.storage.posix_atomic_file_writer import POSIXAtomicFileWriter
from harness.workflow.dataclass_workflow_snapshot_converter import (
    DataclassWorkflowSnapshotConverter,
)
from harness.workflow.workflow_expression_serializer import WorkflowExpressionSerializer
from harness.workflow.workflow_output_snapshot_serializer import (
    WorkflowOutputSnapshotSerializer,
)
from harness.workflow.workflow_persisting import WorkflowPersisting
from harness.workflow.workflow_yaml_serializer import WorkflowYamlSerializer
from harness.workflow.yaml_workflow_persister import YamlWorkflowPersister

"""
solid-name: WorkflowPersisterFactory
solid-category: service
solid-spec: [SPEC-030, SPEC-037, SPEC-053]
solid-description: Provides durable workflow snapshot persistence.
"""


class WorkflowPersisterFactory:
    def make(self) -> WorkflowPersisting:
        condition_serializer = make_condition_serializer()
        expression_serializer = WorkflowExpressionSerializer()
        return YamlWorkflowPersister(
            files=POSIXAtomicFileWriter(),
            workflow_serializer=WorkflowYamlSerializer(
                snapshot_converter=DataclassWorkflowSnapshotConverter(),
                condition_field_rewriter=ConditionFieldRewriter(
                    condition_serializer=condition_serializer,
                ),
                step_rewriters=[
                    RuleStepSnapshotRewriter(
                        condition_serializer=condition_serializer,
                        expression_serializer=expression_serializer,
                    ),
                    OperationStepSnapshotRewriter(expression_serializer),
                ],
                output_serializer=WorkflowOutputSnapshotSerializer(),
                yaml_dumper=SafeYamlDumper(),
            ),
        )
