"""Serves one flow tool and closes the live MCP connection on call."""

import json
import sys

for line in sys.stdin:
    request = json.loads(line)
    if "id" not in request:
        continue
    match request["method"]:
        case "initialize":
            response = {
                "protocolVersion": request["params"]["protocolVersion"],
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "fixture", "version": "1"},
            }
        case "tools/list":
            response = {
                "tools": [
                    {
                        "name": "flow_next",
                        "inputSchema": {"type": "object"},
                    }
                ]
            }
        case "tools/call":
            if sys.argv[1] == "transport":
                sys.exit(1)
            response = {
                "content": [{"type": "text", "text": "fixture rendering failed"}],
                "structuredContent": {
                    "code": "solid-coder.handler-failure",
                    "error": "fixture rendering failed",
                },
                "isError": True,
            }
        case _:
            response = {}
    print(
        json.dumps({"jsonrpc": "2.0", "id": request["id"], "result": response}),
        flush=True,
    )
