"""Drives production workflow MCP calls from a controllable configured CLI."""

import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


def tool(server, name, arguments):
    message = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {"name": name, "arguments": arguments},
    }
    completed = subprocess.run(
        [server["command"], *server["args"]],
        env={**os.environ, **server.get("env", {})},
        input=json.dumps(message) + "\n",
        text=True,
        capture_output=True,
        timeout=15,
        check=True,
    )
    response = json.loads(completed.stdout)["result"]
    assert not response.get("isError"), response
    return json.loads(response["content"][0]["text"])


def issued_call(prompt):
    decoder = json.JSONDecoder()
    for line in prompt.splitlines():
        try:
            value, _ = decoder.raw_decode(line)
        except ValueError:
            continue
        if isinstance(value, dict) and value.get("tool") == "flow_start":
            return value
    raise AssertionError("Worker prompt did not contain its issued MCP call")


def main(arguments):
    prompt = arguments[arguments.index("-p") + 1]
    config = json.loads(arguments[arguments.index("--mcp-config") + 1])
    assert "--strict-mcp-config" in arguments
    assert "--bare" not in arguments
    assert arguments[arguments.index("--tools") + 1] == "Agent"
    assert arguments[arguments.index("--agent") + 1] == "solid-coder-workflow"
    agents = json.loads(arguments[arguments.index("--agents") + 1])
    allowed = arguments[arguments.index("--allowedTools") + 1].split(",")
    assert (
        set(agents["solid-coder-workflow"]["tools"])
        == set(allowed)
        == {
            "Agent(solid-coder-workflow)",
            "mcp__solid-coder-flow-engine__flow_start",
            "mcp__solid-coder-flow-engine__flow_next",
        }
    )
    assert list(config["mcpServers"]) == ["solid-coder-flow-engine"]
    server = config["mcpServers"]["solid-coder-flow-engine"]
    assert int(server["env"]["SOLID_CODER_SUBAGENT_SLOTS"]) > 0
    assert server["env"]["CLAUDE_PROJECT_DIR"] == os.getcwd()
    issued = issued_call(prompt)
    token = issued["arguments"]["delegation_id"]
    started = tool(server, "flow_start", issued["arguments"])
    control = Path(".session-fixture")
    control.mkdir(exist_ok=True)
    record_start(control, token, started)
    if issued["arguments"]["flow"] == "acceptance-review-parent":
        run_coordinator(server, started, control)
    else:
        run_rule(server, started, control, token)
    (control / f"{token}.finished").touch()
    if (control / f"{token}.lose-receipt").exists():
        raise SystemExit(73)
    print(json.dumps({"type": "result", "result": "{}"}))


def run_coordinator(server, started, control):
    run_id = started["run_id"]
    current = tool(
        server,
        "flow_next",
        {
            "run_id": run_id,
            "outputs": {
                started["steps"][0]["instance_id"]: json.loads(
                    (control / "prepared.json").read_text()
                )
            },
        },
    )
    issued = set()
    with ThreadPoolExecutor(max_workers=4) as agents:
        launch_native(current, issued, agents, server, control)
        current = tool(
            server,
            "flow_next",
            {
                "run_id": run_id,
                "outputs": {
                    current["steps"][0]["instance_id"]: {"heading": "Coordinator"}
                },
            },
        )
        deadline = time.monotonic() + 20
        while current["status"] == "waiting":
            assert time.monotonic() < deadline
            launch_native(current, issued, agents, server, control)
            time.sleep(0.05)
            current = tool(server, "flow_next", {"run_id": run_id})
    assert [step["step_id"] for step in current["steps"]] == ["summarize"], current
    finished = tool(
        server,
        "flow_next",
        {
            "run_id": run_id,
            "outputs": {current["steps"][0]["instance_id"]: {"report_ready": True}},
        },
    )
    assert finished["status"] == "done", finished


def launch_native(response, issued, agents, server, control):
    for call in response.get("delegations", []):
        token = call["arguments"]["delegation_id"]
        if token not in issued:
            issued.add(token)
            agents.submit(run_native, call, server, control)


def run_native(call, server, control):
    token = call["arguments"]["delegation_id"]
    started = tool(server, call["tool"], call["arguments"])
    record_start(control, token, started)
    run_rule(server, started, control, token)
    (control / f"{token}.finished").touch()


def record_start(control, token, response):
    (control / f"{token}.started").write_text(
        json.dumps(
            {
                "run_id": response["run_id"],
                "pid": os.getpid(),
            }
        )
    )


def run_rule(server, started, control, token):
    deadline = time.monotonic() + 20
    while not (control / f"{token}.release").exists():
        if (control / "finish-all").exists():
            break
        assert time.monotonic() < deadline
        time.sleep(0.02)
    current = tool(
        server,
        "flow_next",
        {
            "run_id": started["run_id"],
            "outputs": {started["steps"][0]["instance_id"]: {"finding": "Checked"}},
        },
    )
    finished = tool(
        server,
        "flow_next",
        {
            "run_id": started["run_id"],
            "outputs": {current["steps"][0]["instance_id"]: {"accepted": True}},
        },
    )
    assert finished["status"] == "done", finished


if __name__ == "__main__":
    main(sys.argv[1:])
