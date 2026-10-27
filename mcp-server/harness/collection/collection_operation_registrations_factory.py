"""Composes deterministic collection-operation registrations."""

from harness.collection.collection_count_input import CollectionCountInput
from harness.collection.collection_count_operation import CollectionCountOperation
from harness.collection.collection_count_output import CollectionCountOutput
from harness.collection.collection_ratio_input import CollectionRatioInput
from harness.collection.collection_ratio_operation import CollectionRatioOperation
from harness.collection.collection_ratio_output import CollectionRatioOutput
from harness.collection.ratio_value_calculator import RatioValueCalculator
from harness.operation.operation_registration import OperationRegistration

"""
solid-name: CollectionOperationRegistrationsFactory
solid-category: factory
solid-spec: [SPEC-057]
solid-description: Registers reusable typed collection operations owned by the flow engine.
"""


class CollectionOperationRegistrationsFactory:
    def make(self) -> list[OperationRegistration]:
        return [
            OperationRegistration(
                name="collection.count",
                input_model=CollectionCountInput,
                output_model=CollectionCountOutput,
                handler=CollectionCountOperation(),
            ),
            OperationRegistration(
                name="collection.ratio",
                input_model=CollectionRatioInput,
                output_model=CollectionRatioOutput,
                handler=CollectionRatioOperation(RatioValueCalculator()),
            ),
        ]
