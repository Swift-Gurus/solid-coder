"""Transport regression tests for shell writes to Python source files."""

import json
import re
from pathlib import Path

import pytest
from _path_bootstrap import ensure_on_path

ensure_on_path(Path(__file__).resolve().parents[3] / "mcp-server" / "hooks")

from hooks.support.hook_utils import PLUGIN_ROOT
from prevent_bash_file_write import main
from test_utils import call_main, is_denied

"""
solid-name: TestShellPythonWriteGate
solid-category: unit-test
solid-description: Verifies shell write-gate decisions for Python source edits through hook transport.
"""


class TestShellPythonWriteGate:
    @pytest.mark.parametrize(
        ("tool_name", "key"), [("Bash", "command"), ("exec_command", "cmd")]
    )
    @pytest.mark.parametrize(
        ("command", "denied"),
        [
            (
                (
                    "/opt/tools/python3.12 - <<'PY'\n"
                    "from pathlib import Path\n"
                    "target = Path('/src/plugin.py')\n"
                    "target.write_text('updated')\n"
                    "PY"
                ),
                True,
            ),
            (
                """python3 -c "from pathlib import Path; Path('plugin.py').write_bytes(b'x')" """,
                True,
            ),
            ("""cat <<'EOF' > "/src/my plugin.py"\ncontent\nEOF""", True),
            ("printf content >> /src/plugin.py", True),
            ("printf error 2> /src/plugin.py", True),
            ("echo content | tee /src/plugin.py", True),
            ("sed -i '' 's/old/new/' /src/plugin.py", True),
            ("perl -pi -e 's/old/new/' /src/plugin.py", True),
            ("""python3 -c "open('plugin.py', mode='r+')" """, True),
            ("""python3 -c "open('plugin.py', 'xb')" """, True),
            ("""python3 -c "open('plugin.py', 'ab')" """, True),
            ("""python3 -c "Path('plugin.py').open('wb')" """, True),
            ("touch /src/plugin.py", True),
            ("cp /tmp/patch.txt /src/plugin.py", True),
            ("mv /tmp/patch.txt /src/plugin.py", True),
            ("echo content > /src/Existing.swift", True),
            ("rg --files -g '*.py'", False),
            ("cat /src/plugin.py", False),
            ("wc -l < /src/plugin.py", False),
            ("python3 -m pytest tests/test_plugin.py", False),
            ("python3.12 tests/test_plugin.py", False),
            ("python3 -m pytest tests/test_plugin.py > /tmp/results.txt", False),
            ("python3 -m pytest tests/test_plugin.py 2>&1", False),
            ("cat /src/plugin.py | tee /tmp/output.txt", False),
            ("cat /src/plugin.py > /tmp/output.py.log", False),
            ("touch -r /src/plugin.py /tmp/output.txt", False),
            ("cp /src/plugin.py /tmp/output.txt", False),
            ("""printf '%s' 'cat > plugin.py'""", False),
            ("cat <<'EOF'\ncat > plugin.py\nEOF", False),
            ("""python3 -c "print(open('plugin.py', 'rb').read())" """, False),
            (
                (
                    "/opt/tools/python3.12 <<'PY'\n"
                    "from pathlib import Path\n"
                    "print(Path('/src/plugin.py').read_text())\n"
                    "Path('/tmp/results.txt').write_text('ok')\n"
                    "PY"
                ),
                False,
            ),
        ],
    )
    def test_configured_shell_hook_returns_write_decision(
        self, tool_name, key, command, denied
    ):
        config = json.loads((PLUGIN_ROOT / "hooks" / "hooks.json").read_text())
        matching_commands = [
            hook["command"]
            for entry in config["hooks"]["PreToolUse"]
            if re.search(entry["matcher"], tool_name)
            for hook in entry["hooks"]
        ]
        event = {
            "hook_event_name": "PreToolUse",
            "tool_name": tool_name,
            "tool_input": {key: command},
        }

        assert any("prevent_bash_file_write.py" in item for item in matching_commands)
        code, output = call_main(event, main)

        assert (code, is_denied(output)) == (0, denied)
