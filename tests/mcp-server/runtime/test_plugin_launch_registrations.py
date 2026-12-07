"""Verifies every shipped hook and MCP registration starts through the managed launcher."""

import json
import shlex
from importlib import import_module
from pathlib import Path

CodexMcpConfig = import_module(
    "testSupport.mcp-server.runtime.codex_mcp_config"
).CodexMcpConfig

LAUNCHER = "mcp-server/runtime/run-python.sh"
PROJECT_ROOT = Path(__file__).resolve().parents[3]


"""
solid-name: TestPluginLaunchRegistrations
solid-category: unit-test
solid-description: Prevents hook and MCP registrations from launching plugin code with a bare python3.12 instead of the managed launcher.
"""


class TestPluginLaunchRegistrations:
    def _json(self, relative: str) -> dict:
        return json.loads((PROJECT_ROOT / relative).read_text(encoding="utf-8"))

    def _hook_launches(self) -> list[tuple[str, list[str]]]:
        hooks = self._json("hooks/hooks.json")["hooks"]
        launches = []
        for entries in hooks.values():
            for entry in entries:
                for hook in entry["hooks"]:
                    words = shlex.split(hook["command"])
                    launches.append((words[0], words[1:]))
        return launches

    def _server_launches(self, relative: str, key: str) -> list[tuple[str, list[str]]]:
        servers = self._json(relative)[key]
        return [(server["command"], server["args"]) for server in servers.values()]

    def _codex_server_launches(self) -> list[tuple[str, list[str]]]:
        servers = CodexMcpConfig(PROJECT_ROOT).load()["mcpServers"]
        return [(server["command"], server["args"]) for server in servers.values()]

    def _all_launches(self) -> list[tuple[str, list[str]]]:
        return [
            *self._hook_launches(),
            *self._server_launches(".claude-plugin/plugin.json", "mcpServers"),
            *self._codex_server_launches(),
        ]

    def _plugin_relative(self, argument: str) -> str:
        return argument.replace("${CLAUDE_PLUGIN_ROOT:-${PLUGIN_ROOT}}/", "").replace(
            "${CLAUDE_PLUGIN_ROOT}/", ""
        )

    def test_every_registration_launches_through_sh_and_the_launcher(self) -> None:
        launches = self._all_launches()

        assert len(launches) >= 12
        for command, arguments in launches:
            assert command == "sh", (command, arguments)
            assert self._plugin_relative(arguments[0]) == LAUNCHER, arguments
            assert len(arguments) >= 2, arguments

    def test_no_registration_mentions_a_bare_python(self) -> None:
        for command, arguments in self._all_launches():
            assert "python3.12" not in " ".join([command, *arguments])

    def test_every_launched_script_exists(self) -> None:
        for _, arguments in self._all_launches():
            assert (PROJECT_ROOT / self._plugin_relative(arguments[0])).is_file()
            assert (PROJECT_ROOT / arguments[1]).is_file(), arguments[1]
