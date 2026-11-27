from typing import cast

from rpc.rpc_dispatching import RpcDispatching

"""
solid-name: McpToolCallAdapter
solid-category: unit-test
solid-description: Submits integration-test tool invocations as RPC requests.
"""


class McpToolCallAdapter:
    def __init__(self, exchange: RpcDispatching) -> None:
        self._exchange = exchange

    def handle(self, name: str, arguments: dict, meta: dict | None) -> dict:
        return cast(
            dict,
            self._exchange.dispatch(
                "tools/call", 1, {"name": name, "arguments": arguments, "_meta": meta}
            ),
        )
