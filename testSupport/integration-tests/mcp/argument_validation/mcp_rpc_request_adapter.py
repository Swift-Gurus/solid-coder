from typing import cast

from argument_validation.rpc_requesting import RpcRequesting
from rpc.rpc_dispatching import RpcDispatching

"""
solid-name: McpRpcRequestAdapter
solid-category: unit-test
solid-description: Issues RPC requests for integration tests.
"""


class McpRpcRequestAdapter(RpcRequesting):
    def __init__(self, exchange: RpcDispatching) -> None:
        self._exchange = exchange

    def request(self, method: str, params: dict) -> dict:
        return cast(dict, self._exchange.dispatch(method, 1, params))
