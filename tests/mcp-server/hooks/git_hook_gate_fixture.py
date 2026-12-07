"""Feeds shell tool events to the prevent_git_hook_bypass hook script."""

import json
import subprocess
import sys
from pathlib import Path

HOOK_SCRIPT = (
    Path(__file__).resolve().parents[3] / "mcp-server/hooks/prevent_git_hook_bypass.py"
)
_COMMAND_FIELDS = {"Bash": "command", "exec_command": "cmd"}


class GitHookGateFixture:
    def run(self, tool: str, command: str) -> subprocess.CompletedProcess:
        event = {
            "tool_name": tool,
            "tool_input": {_COMMAND_FIELDS.get(tool, "command"): command},
            "session_id": "git-hook-gate-test",
        }
        return subprocess.run(
            [sys.executable, str(HOOK_SCRIPT)],
            input=json.dumps(event),
            capture_output=True,
            text=True,
            check=False,
            timeout=60,
        )

    def run_raw(self, raw: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(HOOK_SCRIPT)],
            input=raw,
            capture_output=True,
            text=True,
            check=False,
            timeout=60,
        )

    def decision(self, tool: str, command: str) -> dict | None:
        completed = self.run(tool, command)
        if completed.returncode != 0:
            raise AssertionError(completed.stderr)
        if not completed.stdout.strip():
            return None
        return json.loads(completed.stdout)["hookSpecificOutput"]
