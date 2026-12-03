from typing import Protocol

"""
solid-name: DelegationSchemaExecuting
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for applying a schema statement in an existing delegation transaction.
"""


class DelegationSchemaExecuting(Protocol):
    def execute(self, sql: str, /) -> object: ...
