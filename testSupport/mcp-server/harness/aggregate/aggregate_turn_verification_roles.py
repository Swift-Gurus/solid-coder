from dataclasses import dataclass

from .aggregate_applicability_verifying import AggregateApplicabilityVerifying
from .aggregate_instruction_order_verifying import AggregateInstructionOrderVerifying
from .aggregate_output_schema_verifying import AggregateOutputSchemaVerifying
from .aggregate_output_serialization_verifying import (
    AggregateOutputSerializationVerifying,
)

"""
solid-name: AggregateTurnVerificationRoles
solid-category: model
solid-description: Supplies independent aggregate verification capabilities.
"""


@dataclass(frozen=True)
class AggregateTurnVerificationRoles:
    instruction_order: AggregateInstructionOrderVerifying
    applicability: AggregateApplicabilityVerifying
    schema: AggregateOutputSchemaVerifying
    serialization: AggregateOutputSerializationVerifying
