"""Builds the newline-delimited JSON-RPC session sent to the flow engine."""

import json

"""
solid-name: SmokeTestRequests
solid-category: utility
solid-description: Builds the protocol session that starts a flow so a server can be exercised end to end.
"""


class SmokeTestRequests:
    INITIALIZE_ID = 1
    FLOW_START_ID = 2

    def render(self) -> str:
        messages = [
            {
                "jsonrpc": "2.0",
                "id": self.INITIALIZE_ID,
                "method": "initialize",
                "params": {
                    "protocolVersion": "2025-06-18",
                    "capabilities": {},
                    "clientInfo": {"name": "eval-prepare", "version": "1"},
                },
            },
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            {
                "jsonrpc": "2.0",
                "id": self.FLOW_START_ID,
                "method": "tools/call",
                "params": {
                    "name": "flow_start",
                    "arguments": {
                        "flow": "solid-file-review-aggregate",
                        "params": {
                            "target": {
                                "kind": "text",
                                "text": "struct Item {}\n",
                                "virtual_path": "item.swift",
                            },
                            "context_sources": [],
                        },
                    },
                },
            },
        ]
        return "".join(json.dumps(message) + "\n" for message in messages)
