from typing import Protocol

"""
solid-name: RpcRequesting
solid-category: abstraction
solid-description: Contract for issuing an RPC request and returning its response.
"""


class RpcRequesting(Protocol):
    def request(self, method: str, params: dict) -> dict: ...
