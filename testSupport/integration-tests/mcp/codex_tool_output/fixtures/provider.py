"""Scripted loopback Responses endpoint; performs no inference or outbound IO."""

import gzip
import json
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread


@contextmanager
def scripted_provider(
    artifacts: Path, wrapped: bool, responses: list[dict] | None = None
):
    requests = []

    """
    solid-name: Handler
    solid-category: unit-test
    solid-description: Serves scripted model responses for integration verification.
    """

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            return None

        def do_GET(self):
            self.send_error(404, "No remote model discovery is required")

        def do_POST(self):
            if self.path != "/v1/responses" or self.headers.get("Authorization"):
                self.send_error(
                    400, "Only credential-free local Responses calls are supported"
                )
                return
            raw = self.rfile.read(int(self.headers["Content-Length"]))
            if self.headers.get("Content-Encoding") == "gzip":
                raw = gzip.decompress(raw)
            request = json.loads(raw)
            requests.append(request)
            (artifacts / f"provider-request-{len(requests)}.json").write_text(
                json.dumps(request, indent=2)
            )
            if len(requests) > (len(responses) if responses is not None else 2):
                self.send_error(400, "Unexpected extra model request")
                return
            if responses is not None:
                item = responses[len(requests) - 1]
            elif len(requests) == 1:
                if wrapped:
                    item = {
                        "id": "cc_fixture",
                        "type": "custom_tool_call",
                        "name": "exec",
                        "namespace": "functions",
                        "input": "text(await tools.mcp__probe_flow__flow_next({}));",
                        "call_id": "call_fixture",
                    }
                else:
                    item = {
                        "id": "fc_fixture",
                        "type": "function_call",
                        "name": "flow_next",
                        "namespace": "mcp__probe_flow",
                        "arguments": "{}",
                        "call_id": "call_fixture",
                    }
            else:
                item = {
                    "id": "msg_fixture",
                    "type": "message",
                    "role": "assistant",
                    "status": "completed",
                    "content": [
                        {
                            "type": "output_text",
                            "text": "transport complete",
                            "annotations": [],
                        }
                    ],
                }
            response = {
                "id": f"resp_fixture_{len(requests)}",
                "object": "response",
                "created_at": 0,
                "status": "completed",
                "output": [item],
                "usage": {"input_tokens": 1, "output_tokens": 1, "total_tokens": 2},
            }
            frames = [
                (
                    "response.created",
                    {
                        "type": "response.created",
                        "response": {**response, "status": "in_progress", "output": []},
                    },
                ),
                (
                    "response.output_item.added",
                    {
                        "type": "response.output_item.added",
                        "output_index": 0,
                        "item": item,
                    },
                ),
                (
                    "response.output_item.done",
                    {
                        "type": "response.output_item.done",
                        "output_index": 0,
                        "item": item,
                    },
                ),
                (
                    "response.completed",
                    {"type": "response.completed", "response": response},
                ),
            ]
            body = "".join(
                "event: " + kind + "\ndata: " + json.dumps(data) + "\n\n"
                for kind, data in frames
            ).encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}/v1"
        finally:
            server.shutdown()
            thread.join(timeout=5)
            if thread.is_alive():
                raise RuntimeError("Loopback provider failed to shut down")
