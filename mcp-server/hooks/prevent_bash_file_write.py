"""PreToolUse hook for shell writes to source code files and reads of MCP chunk files.

Prevents agents from using Bash to:
  1. Write or modify source code files (sed -i, perl -pi, tee, redirects, etc.).
     Source code changes must go through apply_patch or the Write or Edit tools so the
     pre-write quality gate can review.
  2. Read MCP chunk files. When an MCP tool returns content too large to fit
     in a single response, it writes numbered chunk files prefixed with
     "solid-coder-" and instructs the agent to read them with the Read tool.
     Using Bash (cat, head, tail, etc.) skips or truncates chunks — use the
     Read tool instead.

Allows:
  - Redirects to /dev/null
  - stderr redirects to non-source files
  - File-descriptor redirects (>&1, >&2)
  - Read redirects (< file)
  - Any write that does not target a protected extension
"""

import ast
import shlex
import sys
from pathlib import Path
from textwrap import dedent

_MCP_DIR = Path(__file__).resolve().parents[1]
if str(_MCP_DIR) not in sys.path:
    sys.path.insert(0, str(_MCP_DIR))

from bash_write_gate import BashWriteGate
from chunk_read_gate import ChunkReadGate
from default_hook_event_parser import DefaultHookEventParser
from hook_event_parsing import HookEventParsing
from hooks.shell_write.python_ast_call_reader import PythonAstCallReader
from hooks.shell_write.python_ast_value_resolver import PythonAstValueResolver
from hooks.shell_write.python_file_write_policy import (
    IN_PLACE_OPTION,
    PythonFileWritePolicy,
)
from hooks.shell_write.python_invocation_write_policy import PythonInvocationWritePolicy
from hooks.shell_write.python_shell_write_gate import (
    CommandChecking,
    PythonShellWriteGate,
)
from hooks.shell_write.python_source_write_detector import PythonSourceWriteDetector
from hooks.shell_write.shell_command_scanner import SHELL_TOKENS, ShellCommandScanner
from hooks.shell_write.shell_heredoc_reader import ShellHeredocReader
from hooks.shell_write.shell_python_program_reader import (
    PYTHON_INTERPRETER,
    ShellPythonProgramReader,
)
from hooks.support.hook_utils import GateHandling, HookGateFactory, parse_hook_event
from hooks.support.shell_command_fields import ShellCommandFields

_gate = HookGateFactory().build()

_shell_fields = ShellCommandFields({"Bash": "command", "exec_command": "cmd"})
_python_ast_values = PythonAstValueResolver()
_event_parser = DefaultHookEventParser(parse_hook_event)

"""
solid-name: BashGateCoordinator
solid-category: service
solid-description: Coordinates shell hook checks and issues the corresponding permission decision.
"""


class BashGateCoordinator:
    """Runs enabled Bash gate checks in order and issues the appropriate decision."""

    def __init__(
        self,
        chunk_gate: CommandChecking,
        read_gate: CommandChecking | None,
        write_gate: CommandChecking,
        gate: GateHandling,
    ) -> None:
        self._chunk = chunk_gate
        self._read = read_gate
        self._write = write_gate
        self._gate = gate

    def run(self, tool_name: str, command: str) -> None:
        if not _shell_fields.supports(tool_name) or not command:
            self._gate.allow()
            return

        if msg := self._chunk.check(command):
            self._gate.block(msg)
            return

        if self._read is not None and (name := self._read.check(command)):
            self._gate.block(
                f"[file-read-gate] Bash file read blocked ({name}). "
                "Use the Read tool instead — it provides proper content with line numbers "
                "and ensures consistent access through the quality pipeline."
            )
            return

        if name := self._write.check(command):
            self._gate.block(
                f"[file-write-gate] Bash file write blocked ({name}). "
                "Use apply_patch or the Write tool to create or modify files — "
                "this ensures the pre-write quality gate can review the content."
            )
        else:
            self._gate.allow()


_coordinator = BashGateCoordinator(
    chunk_gate=ChunkReadGate(),
    # Legacy source-file read restriction disabled; its implementation is retained.
    read_gate=None,
    write_gate=PythonShellWriteGate(
        wrapped=BashWriteGate(),
        scanner=ShellCommandScanner(
            token_search=SHELL_TOKENS.search,
            unquote=lambda word: shlex.split(word)[0],
            heredoc_reader=ShellHeredocReader(),
        ),
        policies=(
            PythonFileWritePolicy(lambda arg: bool(IN_PLACE_OPTION.fullmatch(arg))),
            PythonInvocationWritePolicy(
                reader=ShellPythonProgramReader(
                    lambda executable: bool(PYTHON_INTERPRETER.fullmatch(executable))
                ),
                detector=PythonSourceWriteDetector(
                    calls=PythonAstCallReader(
                        nodes=lambda code: ast.walk(ast.parse(dedent(code))),
                        values=_python_ast_values,
                    ),
                    values=_python_ast_values,
                ),
            ),
        ),
    ),
    gate=_gate,
)


def main(
    coordinator: BashGateCoordinator = _coordinator,
    gate: GateHandling = _gate,
    event_parser: HookEventParsing = _event_parser,
) -> None:
    parsed = event_parser.parse(sys.stdin.read())
    if parsed is None:
        gate.allow()
        return
    tool_name, tool_input, _, _, _ = parsed
    name = str(tool_name or "")
    command = _shell_fields.command(name, tool_input)
    coordinator.run(name, command)


if __name__ == "__main__":
    main()
