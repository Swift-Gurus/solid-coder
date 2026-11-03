"""Synthetic MCP endpoint served by the production stdio transport."""

import json
import sys
from pathlib import Path

sys.path.insert(0, sys.argv[1])
from transport.mcp_server_factory import MCPServerFactory

artifacts = Path(sys.argv[2])
server = MCPServerFactory().build("probe-flow")


@server.tool(
    name="flow_next",
    description="Returns synthetic transport evidence.",
    input_schema={"type": "object", "properties": {}, "additionalProperties": False},
)
def flow_next():
    with (artifacts / "tool-calls.jsonl").open("a") as stream:
        stream.write(json.dumps("flow_next") + "\n")
    return json.loads((artifacts / "payload.json").read_text())["payload"]


@server.tool(
    name="unused_probe",
    description="Unused transport negative control.",
    input_schema={"type": "object", "properties": {}, "additionalProperties": False},
)
def unused_probe():
    with (artifacts / "tool-calls.jsonl").open("a") as stream:
        stream.write(json.dumps("unused_probe") + "\n")
    raise RuntimeError("The unused tool must not execute")


server.run()
