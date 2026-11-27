from typing import Protocol

"""
solid-name: WorkflowToolsRegistering
solid-category: abstraction
solid-description: Contract for registering the workflow tool set.
"""


class WorkflowToolsRegistering(Protocol):
    def register_all(self) -> None: ...
