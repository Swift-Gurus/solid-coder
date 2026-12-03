"""Exchanges overlapping JSON-RPC requests on one workflow connection."""

import json
from queue import Queue
from subprocess import Popen
from threading import Thread
from time import monotonic

"""
solid-name: LinkedFlowConnection
solid-category: test-support
solid-spec: [SPEC-081]
solid-description: Drives concurrent workflow MCP calls and cancellation on a persistent stream.
"""


class LinkedFlowConnection:
    def __init__(self, process: Popen, session: str, host: dict | None) -> None:
        self._process = process
        self._metadata = {"threadId": session}
        if host is not None:
            self._metadata["solidCoderWorkflowHost"] = host
        self._incoming = Queue()
        self._responses = {}
        Thread(target=self._read, daemon=True).start()

    def send_tool(self, request_id: int, name: str, arguments: dict) -> None:
        self.send(
            request_id,
            "tools/call",
            {"name": name, "arguments": arguments, "_meta": self._metadata},
        )

    def send(self, request_id: int | None, method: str, params: dict) -> None:
        message = {"jsonrpc": "2.0", "method": method, "params": params}
        if request_id is not None:
            message["id"] = request_id
        self._process.stdin.write(json.dumps(message) + "\n")
        self._process.stdin.flush()

    def receive(self, request_id: int, timeout: float = 6) -> dict:
        deadline = monotonic() + timeout
        while request_id not in self._responses:
            reply = self._incoming.get(timeout=max(0, deadline - monotonic()))
            self._responses[reply["id"]] = reply
        return self._responses.pop(request_id)

    def receive_tool(self, request_id: int, timeout: float = 6) -> dict:
        response = self.receive(request_id, timeout)
        result = response["result"]
        assert not result.get("isError"), result
        return json.loads(result["content"][0]["text"])

    def _read(self) -> None:
        for line in self._process.stdout:
            self._incoming.put(json.loads(line))
