"""
solid-description: Blocks releases whose packaged plugin cannot provision its own runtime, serve MCP or enforce deterministic hook denials on a host that only provides python3.12 (or uv) outside the development environment.
solid-category: utility
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

PACKAGE_PATHS = (
    ".claude-plugin",
    ".codex-plugin",
    "codex.mcp.json",
    "agents",
    "hooks",
    "mcp-server",
    "references",
    "requirements-runtime.txt",
    "skills",
    "spec-driven-development",
    "workflows",
)


def copy_package(root: Path, destination: Path) -> None:
    for relative in PACKAGE_PATHS:
        source, target = root / relative, destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        if source.is_dir():
            shutil.copytree(
                source,
                target,
                ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".venv"),
            )
        else:
            shutil.copy2(source, target)


def clean_environment(
    home: Path, host_bin: Path, plugin: Path, project: Path
) -> dict[str, str]:
    environment = {
        "HOME": str(home),
        "PATH": f"{host_bin}:/usr/bin:/bin",
        "XDG_CACHE_HOME": str(home / ".cache"),
        "CLAUDE_PLUGIN_ROOT": str(plugin),
        "PLUGIN_ROOT": str(plugin),
        "CLAUDE_PROJECT_DIR": str(project),
        "PYTHONNOUSERSITE": "1",
    }
    for key in (
        "HTTPS_PROXY",
        "HTTP_PROXY",
        "ALL_PROXY",
        "NO_PROXY",
        "https_proxy",
        "http_proxy",
        "all_proxy",
        "no_proxy",
        "SSL_CERT_FILE",
        "REQUESTS_CA_BUNDLE",
        "PIP_CERT",
        "PIP_INDEX_URL",
        "PIP_EXTRA_INDEX_URL",
        "PIP_FIND_LINKS",
        "PIP_NO_INDEX",
    ):
        if key in os.environ:
            environment[key] = os.environ[key]
    return environment


def run_process(
    command: list[str], payload: str, project: Path, environment: dict[str, str]
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        command,
        input=payload,
        cwd=project,
        env=environment,
        text=True,
        capture_output=True,
        timeout=600,
        check=False,
    )


def check_mcp(
    server: dict[str, Any], plugin: Path, project: Path, environment: dict[str, str]
) -> None:
    arguments = []
    for argument in server["args"]:
        expanded = argument.replace("${CLAUDE_PLUGIN_ROOT}", str(plugin))
        if not expanded.startswith("-") and (plugin / expanded).is_file():
            expanded = str(plugin / expanded)
        arguments.append(expanded)
    messages = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
        {"jsonrpc": "2.0", "method": "notifications/initialized", "params": {}},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
    ]
    result = run_process(
        [server["command"], *arguments],
        "".join(json.dumps(message) + "\n" for message in messages),
        project,
        environment,
    )
    if result.returncode:
        raise RuntimeError(f"MCP exited {result.returncode}: {result.stderr}")
    responses = [
        json.loads(line) for line in result.stdout.splitlines() if line.strip()
    ]
    if (
        [response.get("id") for response in responses] != [1, 2]
        or not responses[0].get("result", {}).get("protocolVersion")
        or not responses[1].get("result", {}).get("tools")
    ):
        raise ValueError(
            f"Invalid MCP initialize/tools/list responses: {result.stdout}"
        )


LAUNCHER = "mcp-server/runtime/run-python.sh"


def launcher_command(plugin: Path, script: Path, *arguments: str) -> list[str]:
    return ["sh", str(plugin / LAUNCHER), str(script), *arguments]


def check_linked_workflow_bundle(
    plugin: Path, project: Path, environment: dict[str, str]
) -> None:
    discovery = """
from pathlib import Path
import sys
package = Path(sys.argv[1])
sys.path.insert(0, str(package / "mcp-server"))
from harness.workflow.workflow_catalog_factory import WorkflowCatalogFactory

bundle = WorkflowCatalogFactory().make().resolve(
    "solid-file-review-parallel", [str(package / "workflows")]
)
expected = package / "workflows/review/bundles/solid-file-review-parallel/workflow.yaml"
if bundle is None or bundle.entry_path != expected.resolve():
    raise RuntimeError("The installed parallel review bundle is not discoverable by ID")
"""
    discovery_script = plugin.parent / "discover_parallel_bundle.py"
    discovery_script.write_text(discovery, encoding="utf-8")
    found = run_process(
        launcher_command(plugin, discovery_script, str(plugin)),
        "",
        project,
        environment,
    )
    if found.returncode:
        raise RuntimeError(found.stderr or found.stdout)
    supervisor = run_process(
        launcher_command(
            plugin,
            plugin
            / "mcp-server/harness/delegation/session/session_supervisor_process.py",
            "--help",
        ),
        "",
        project,
        environment,
    )
    if supervisor.returncode:
        raise RuntimeError(supervisor.stderr or supervisor.stdout)
    config = project / ".solid-coder"
    config.mkdir(exist_ok=True)
    (config / "config.toml").write_text(
        "[feature_flags]\nflow_plain_text_response = false\n", encoding="utf-8"
    )
    work = config / "workflows"
    documents = {
        "release-smoke-worker": [
            {"id": "verify", "prompt": "Verify the copied runtime."}
        ],
        "release-smoke-parent": [
            {
                "include": {"workflow": "release-smoke-worker"},
                "as": "worker",
                "delegate": "subagent",
            }
        ],
    }
    for name, steps in documents.items():
        package = work / name
        package.mkdir(parents=True)
        (package / "workflow.yaml").write_text(
            json.dumps({"id": name, "name": name, "max_turns": 4, "steps": steps}),
            encoding="utf-8",
        )
    command = launcher_command(plugin, plugin / "mcp-server/flow_engine/server.py")
    parent = call_workflow_tool(
        command,
        project,
        environment,
        "flow_start",
        {"flow": "release-smoke-parent", "isolated": True},
    )
    if parent.get("status") != "waiting" or len(parent.get("delegations", [])) != 1:
        raise RuntimeError(
            f"Installed parent did not offer one linked worker: {parent}"
        )
    offer = parent["delegations"][0]
    child = call_workflow_tool(
        command, project, environment, offer["tool"], offer["arguments"]
    )
    completed = call_workflow_tool(
        command,
        project,
        environment,
        "flow_next",
        {"run_id": child["run_id"], "outputs": {child["steps"][0]["instance_id"]: {}}},
    )
    joined = call_workflow_tool(
        command, project, environment, "flow_next", {"run_id": parent["run_id"]}
    )
    if [completed.get("status"), joined.get("status")] != ["done", "done"]:
        raise RuntimeError(
            f"Installed linked workflow did not settle: {completed}, {joined}"
        )


def call_workflow_tool(
    command: list[str],
    project: Path,
    environment: dict[str, str],
    tool: str,
    arguments: dict[str, Any],
) -> dict[str, Any]:
    result = run_process(
        command,
        json.dumps(
            {
                "id": 1,
                "jsonrpc": "2.0",
                "method": "tools/call",
                "params": {"name": tool, "arguments": arguments},
            }
        )
        + "\n",
        project,
        environment,
    )
    if result.returncode:
        raise RuntimeError(result.stderr or result.stdout)
    response = json.loads(result.stdout)
    payload = response.get("result", {})
    if not payload.get("content") or payload.get("isError"):
        raise RuntimeError(f"Installed workflow tool returned an error: {response}")
    return json.loads(payload["content"][0]["text"])


def check_hook(
    command: str, project: Path, environment: dict[str, str], *, invalid_config: bool
) -> None:
    config = project / ".solid-coder" / "config.toml"
    if invalid_config:
        config.parent.mkdir(exist_ok=True)
        config.write_text('code_review_on_write_enabled = "not-a-boolean"\n')
    try:
        result = run_process(
            ["/bin/sh", "-c", command],
            json.dumps(
                {
                    "tool_name": "Read",
                    "tool_input": {},
                    "cwd": str(project),
                    "session_id": "release-smoke",
                }
            ),
            project,
            environment,
        )
    finally:
        if invalid_config:
            config.unlink()
    if not invalid_config:
        if result.returncode:
            raise RuntimeError(f"Hook startup failed: {result.stderr}\n{result.stdout}")
        if result.stdout.strip():
            json.loads(result.stdout)
        return
    denied = result.returncode == 2
    if result.stdout.strip():
        output = json.loads(result.stdout)
        denied = (
            denied
            or output.get("hookSpecificOutput", {}).get("permissionDecision") == "deny"
            or output.get("decision") == "block"
        )
    if not denied or "config" not in (result.stdout + result.stderr).lower():
        raise RuntimeError(
            f"Hook did not deny invalid config: {result.returncode}\n{result.stdout}\n{result.stderr}"
        )


def smoke(root: Path, interpreter: Path) -> list[str]:
    failures: list[str] = []
    with tempfile.TemporaryDirectory(prefix="solid-coder release ") as directory:
        scratch = Path(directory)
        plugin, project, home = [
            scratch / name for name in ("installed plugin", "unrelated project", "home")
        ]
        for path in (plugin, project, home):
            path.mkdir()
        copy_package(root, plugin)
        environment = clean_environment(
            home, interpreter.absolute().parent, plugin, project
        )
        selected = shutil.which("python3.12", path=environment["PATH"])
        if selected is None or Path(selected).resolve() != interpreter.resolve():
            raise ValueError(
                "Selected host interpreter must provide python3.12 in its bin directory"
            )
        print(f"Host Python: {selected}", flush=True)
        claude = json.loads((plugin / ".claude-plugin/plugin.json").read_text())
        codex = json.loads((plugin / ".codex-plugin/plugin.json").read_text())
        if claude["version"] != codex["version"]:
            raise ValueError("Claude and Codex manifest versions disagree")
        checkout = json.loads((plugin / codex["mcpServers"]).read_text())
        if set(claude["mcpServers"]) != {
            "apple-build",
            "docs",
            "flow-engine",
            "pipeline",
            "specs",
        }:
            raise ValueError("Claude manifest must configure all supported MCP servers")
        if set(checkout["mcpServers"]) != {
            f"solid-coder-{name}" for name in claude["mcpServers"]
        }:
            raise ValueError("Codex manifest must configure all supported MCP servers")
        checks: list[tuple[str, dict[str, Any]]] = [
            (f"{host}/{name}", server)
            for host, servers in (
                ("claude", claude["mcpServers"]),
                ("codex", checkout["mcpServers"]),
            )
            for name, server in servers.items()
        ]
        for name, server in checks:
            try:
                check_mcp(server, plugin, project, environment)
                print(f"PASS {name}", flush=True)
            except (
                OSError,
                ValueError,
                RuntimeError,
                subprocess.SubprocessError,
            ) as error:
                failures.append(f"{name}: {error}")
                return failures
        hooks = json.loads((plugin / "hooks/hooks.json").read_text())
        commands = [
            hook["command"]
            for entries in hooks["hooks"].values()
            for entry in entries
            for hook in entry["hooks"]
        ]
        command = next(
            command for command in commands if "pre_write_gate.py" in command
        )
        for startup in commands:
            name = startup.rsplit("/", 1)[-1]
            try:
                check_hook(startup, project, environment, invalid_config=False)
                print(f"PASS hook startup {name}", flush=True)
            except (
                OSError,
                ValueError,
                RuntimeError,
                subprocess.SubprocessError,
            ) as error:
                failures.append(f"{name}: {error}")
        try:
            check_hook(command, project, environment, invalid_config=True)
            print("PASS write gate invalid-config denial", flush=True)
        except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
            failures.append(f"write gate invalid-config denial: {error}")
        try:
            check_linked_workflow_bundle(plugin, project, environment)
            print(
                "PASS installed parallel workflow discovery and linked execution",
                flush=True,
            )
        except (
            OSError,
            ValueError,
            RuntimeError,
            KeyError,
            IndexError,
            subprocess.SubprocessError,
        ) as error:
            failures.append(f"installed parallel workflow: {error}")
    return failures


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--plugin-root", type=Path, default=Path(__file__).resolve().parents[1]
    )
    parser.add_argument(
        "--python",
        type=Path,
        default=Path(os.environ.get("DESKTOP_PYTHON", sys._base_executable)),
        help="Host python3.12 executable that only bootstraps the plugin's own runtime; defaults to base Python, never the active virtualenv",
    )
    options = parser.parse_args()
    try:
        failures = smoke(options.plugin_root.resolve(), options.python.absolute())
    except (
        OSError,
        ValueError,
        RuntimeError,
        KeyError,
        StopIteration,
        subprocess.SubprocessError,
    ) as error:
        print(f"Release smoke failed: {error}", file=sys.stderr)
        return 1
    for failure in failures:
        print(f"FAIL {failure}", file=sys.stderr)
    if failures:
        return 1
    print(
        "Release smoke passed: copied package, self-provisioned runtime, both hosts, all hook startups, config-error denial, and linked workflows"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
