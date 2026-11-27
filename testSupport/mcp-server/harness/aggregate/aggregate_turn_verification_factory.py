"""Constructs independent aggregate-turn verification roles."""

from unittest import TestCase

from harness.aggregate.aggregate_item_schema_builder import AggregateItemSchemaBuilder
from harness.aggregate.aggregate_prompt_renderer_factory import (
    AggregatePromptRendererFactory,
)
from harness.aggregate.aggregate_response_schema_builder import (
    AggregateResponseSchemaBuilder,
)
from harness.aggregate.aggregate_step_schema_builder import AggregateStepSchemaBuilder
from harness.aggregate.aggregate_turn_compiler import AggregateTurnCompiler
from harness.aggregate.aggregate_workflow_schema_builder import (
    AggregateWorkflowSchemaBuilder,
)
from harness.schema.output_spec_schema_serializer import OutputSpecSchemaSerializer
from harness.schema.strict_object_schema_builder import StrictObjectSchemaBuilder

from .aggregate_applicability_verification import AggregateApplicabilityVerification
from .aggregate_instruction_order_verification import (
    AggregateInstructionOrderVerification,
)
from .aggregate_output_schema_verification import AggregateOutputSchemaVerification
from .aggregate_output_serialization_verification import (
    AggregateOutputSerializationVerification,
)
from .aggregate_turn_verification_roles import AggregateTurnVerificationRoles

"""
solid-name: AggregateTurnVerificationFactory
solid-category: factory
solid-description: Creates aggregate-turn verification roles.
"""


class AggregateTurnVerificationFactory:
    def make(self, assertions: TestCase) -> AggregateTurnVerificationRoles:
        object_schema_builder = StrictObjectSchemaBuilder()
        compiler = AggregateTurnCompiler(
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
        )
        return AggregateTurnVerificationRoles(
            instruction_order=AggregateInstructionOrderVerification(
                compiler.compile, assertions
            ),
            applicability=AggregateApplicabilityVerification(
                compiler.compile, assertions
            ),
            schema=AggregateOutputSchemaVerification(compiler.compile, assertions),
            serialization=AggregateOutputSerializationVerification(
                compiler.compile, assertions
            ),
        )
