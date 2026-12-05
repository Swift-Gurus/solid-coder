"""Sends tool calls to independently started production MCP servers."""

import json
import os
import subprocess
import sys
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from parallel_delegation.linked_flow_connection import LinkedFlowConnection

_REPOSITORY = Path(__file__).resolve().parents[4]
_SERVER = _REPOSITORY / "mcp-server/flow_engine/server.py"

"""
solid-name: LinkedFlowProcess
solid-category: test-support
solid-spec: [SPEC-080]
solid-description: Drives a tool call through the dedicated MCP server in a fresh OS process.
"""


class LinkedFlowProcess:
    def __init__(
        self,
        project: Path,
        session: str,
        host: dict | None = None,
        environment: dict[str, str] | None = None,
    ) -> None:
        self._project = project
        self._session = session
        self._host = host
        self._environment = environment or {}

    def exchange(self, name: str, arguments: dict) -> dict:
        return self.request(
            "tools/call",
            {
                "name": name,
                "arguments": arguments,
                "_meta": {
                    "threadId": self._session,
                    **(
                        {"solidCoderWorkflowHost": self._host}
                        if self._host is not None
                        else {}
                    ),
                },
            },
        )

    def request(self, method: str, params: dict) -> dict:
        request = {"id": 1, "jsonrpc": "2.0", "method": method, "params": params}
        completed = subprocess.run(
            [sys.executable, str(_SERVER)],
            cwd=self._project,
            env={**os.environ, **self._environment},
            input=json.dumps(request) + "\n",
            text=True,
            capture_output=True,
            check=True,
            timeout=15,
        )
        return json.loads(completed.stdout)

    @contextmanager
    def connect(self) -> Iterator[LinkedFlowConnection]:
        with subprocess.Popen(
            [sys.executable, str(_SERVER)],
            cwd=self._project,
            env={**os.environ, **self._environment},
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
        ) as process:
            try:
                yield LinkedFlowConnection(process, self._session, self._host)
            finally:
                process.terminate()

    def call(self, name: str, arguments: dict) -> dict:
        response = self.exchange(name, arguments)
        assert "error" not in response, response
        result = response["result"]
        assert not result.get("isError"), result
        return json.loads(result["content"][0]["text"])
