from typing import Protocol

"""
solid-name: AggregateOutputSerializationVerifying
solid-category: abstraction
solid-description: Contract for verifying aggregate unconstrained data and file output serialization.
"""


class AggregateOutputSerializationVerifying(Protocol):
    def verify_output_serialization(self) -> None: ...
