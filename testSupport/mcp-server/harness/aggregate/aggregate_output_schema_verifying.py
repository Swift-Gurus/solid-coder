from typing import Protocol

"""
solid-name: AggregateOutputSchemaVerifying
solid-category: abstraction
solid-description: Contract for verifying aggregate exact item and step output contracts.
"""


class AggregateOutputSchemaVerifying(Protocol):
    def verify_exact_outputs(self) -> None: ...
