from typing import Protocol

"""
solid-name: DelegationDriverRetiring
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for retiring the driver associations of a terminal workflow owner.
"""


class DelegationDriverRetiring(Protocol):
    def retire(self, owner_id: str) -> None: ...
