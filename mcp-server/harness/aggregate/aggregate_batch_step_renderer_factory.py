"""Assembles aggregate batch rendering."""

from harness.aggregate.aggregate_assignment_collector import (
    AggregateAssignmentCollector,
)
from harness.aggregate.aggregate_batch_step_renderer import AggregateBatchStepRenderer
from harness.aggregate.aggregate_item_schema_builder import AggregateItemSchemaBuilder
from harness.aggregate.aggregate_prompt_renderer_factory import (
    AggregatePromptRendererFactory,
)
from harness.aggregate.aggregate_response_schema_builder import (
    AggregateResponseSchemaBuilder,
)
from harness.aggregate.aggregate_step_schema_builder import AggregateStepSchemaBuilder
from harness.aggregate.aggregate_submission_instruction_renderer import (
    AggregateSubmissionInstructionRenderer,
)
from harness.aggregate.aggregate_turn_compiler import AggregateTurnCompiler
from harness.aggregate.aggregate_workflow_schema_builder import (
    AggregateWorkflowSchemaBuilder,
)
from harness.schema.output_spec_schema_serializer import OutputSpecSchemaSerializer
from harness.schema.strict_object_schema_builder import StrictObjectSchemaBuilder
from serialization.json_serializer import JsonSerializer

"""
solid-name: AggregateBatchStepRendererFactory
solid-category: service
solid-spec: [SPEC-045, SPEC-052]
solid-description: Assembles aggregate assignment rendering and strict response-schema construction.
"""


class AggregateBatchStepRendererFactory:
    def make(self) -> AggregateBatchStepRenderer:
        object_schema_builder = StrictObjectSchemaBuilder()
        return AggregateBatchStepRenderer(
            assignments=AggregateAssignmentCollector(),
            compiler=AggregateTurnCompiler(
                prompt_renderer=AggregatePromptRendererFactory().make(),
                schema_builder=AggregateResponseSchemaBuilder(
                    item_schema_builder=AggregateItemSchemaBuilder(
                        workflow_schema_builder=AggregateWorkflowSchemaBuilder(
                            step_schema_builder=AggregateStepSchemaBuilder(
                                output_serializer=OutputSpecSchemaSerializer(),
                                object_schema_builder=object_schema_builder,
                            ),
                            object_schema_builder=object_schema_builder,
                        ),
                        object_schema_builder=object_schema_builder,
                    ),
                    object_schema_builder=object_schema_builder,
                ),
            ),
            submission_instructions=AggregateSubmissionInstructionRenderer(),
            json_serializer=JsonSerializer(),
        )
