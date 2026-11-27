from typing import Protocol

"""
solid-name: AggregateInstructionOrderVerifying
solid-category: abstraction
solid-description: Contract for verifying aggregate instruction ordering and deduplication.
"""


class AggregateInstructionOrderVerifying(Protocol):
    def verify_instruction_order(self) -> None: ...
