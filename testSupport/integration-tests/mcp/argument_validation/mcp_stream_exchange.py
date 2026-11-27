import json
from io import BytesIO
from typing import Any

from stdio.message_transport_running import MessageTransportRunning

"""
solid-name: McpStreamExchange
solid-category: unit-test
solid-description: Dispatches integration-test RPC requests and returns their responses.
"""


class McpStreamExchange:
    def __init__(
        self, server: MessageTransportRunning, incoming: BytesIO, outgoing: BytesIO
    ) -> None:
        self._server = server
        self._incoming = incoming
        self._outgoing = outgoing

    def dispatch(self, method: str, id: Any, params: dict) -> dict:
        self._incoming.seek(0)
        self._incoming.truncate()
        payload = {"jsonrpc": "2.0", "id": id, "method": method, "params": params}
        self._incoming.write(json.dumps(payload).encode() + b"\n")
        self._incoming.seek(0)
        self._outgoing.seek(0)
        self._outgoing.truncate()
        self._server.run()
        return json.loads(self._outgoing.getvalue())
