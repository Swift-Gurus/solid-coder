"""PreToolUse hook that blocks shell commands which skip git hooks.

Blocks, on any git invocation inside a (possibly compound) shell command:
  - --no-verify on commit, push, merge, rebase, cherry-pick, am
  - -n (alone or clustered) on git commit
  - inline LEFTHOOK=0/false, or inline LEFTHOOK_EXCLUDE/LEFTHOOK_SKIP on commit/push
  - core.hooksPath overrides through git -c or git config

Allows everything else, including git push -n and reading core.hooksPath.
"""

import shlex
import sys
from pathlib import Path

_MCP_DIR = Path(__file__).resolve().parents[1]
if str(_MCP_DIR) not in sys.path:
    sys.path.insert(0, str(_MCP_DIR))

from default_hook_event_parser import DefaultHookEventParser
from hook_event_parsing import HookEventParsing
from hooks.git_hook_gate.commit_short_no_verify_policy import (
    CommitShortNoVerifyPolicy,
)
from hooks.git_hook_gate.environment_assignment import EnvironmentAssignment
from hooks.git_hook_gate.exported_env_segment_check import ExportedEnvSegmentCheck
from hooks.git_hook_gate.git_config_env_policy import GitConfigEnvPolicy
from hooks.git_hook_gate.git_hook_bypass_gate import GitHookBypassGate
from hooks.git_hook_gate.git_hook_gate_coordinator import GitHookGateCoordinator
from hooks.git_hook_gate.git_invocation_reader import GitInvocationReader
from hooks.git_hook_gate.git_option_reader import GitOptionReader
from hooks.git_hook_gate.git_segment_check import GitSegmentCheck
from hooks.git_hook_gate.hooks_path_policy import HooksPathPolicy
from hooks.git_hook_gate.lefthook_env_policy import LefthookEnvPolicy
from hooks.git_hook_gate.nested_shell_script_gate import NestedShellScriptGate
from hooks.git_hook_gate.no_verify_policy import NoVerifyPolicy
from hooks.git_hook_gate.shell_script_reader import ShellScriptReader
from hooks.git_hook_gate.substring_bypass_checker import SubstringBypassChecker
from hooks.shell_write.shell_command_scanner import SHELL_TOKENS, ShellCommandScanner
from hooks.shell_write.shell_heredoc_reader import ShellHeredocReader
from hooks.support.hook_utils import GateHandling, HookGateFactory, parse_hook_event
from hooks.support.shell_command_fields import ShellCommandFields

_HOOK_SUBCOMMANDS = frozenset(
    {"commit", "push", "merge", "rebase", "cherry-pick", "am"}
)
_COMMIT_VALUE_LETTERS = frozenset("mFCctSu")
_GLOBAL_VALUE_OPTIONS = frozenset(
    {"-C", "--git-dir", "--work-tree", "--namespace", "--super-prefix", "--exec-path"}
)
_LONG_VALUE_OPTIONS = {
    "commit": frozenset(
        {
            "--message",
            "--file",
            "--author",
            "--date",
            "--template",
            "--reuse-message",
            "--reedit-message",
            "--fixup",
            "--squash",
            "--cleanup",
        }
    ),
    "push": frozenset({"--push-option", "--repo", "--receive-pack", "--exec"}),
    "merge": frozenset({"--message", "--file", "--strategy", "--strategy-option"}),
    "rebase": frozenset({"--exec", "--strategy", "--strategy-option", "--onto"}),
    "cherry-pick": frozenset({"--strategy", "--strategy-option"}),
    "am": frozenset({"--directory", "--whitespace"}),
}
_SHORT_VALUE_LETTERS = {
    "commit": _COMMIT_VALUE_LETTERS,
    "push": frozenset("o"),
    "merge": frozenset("mFsX"),
    "rebase": frozenset("xsX"),
    "cherry-pick": frozenset("msX"),
    "am": frozenset(),
}
_SHELLS = frozenset({"sh", "bash", "zsh", "dash"})
_MAX_NESTING_DEPTH = 3
_FALLBACK_MARKERS = ("--no-verify", "core.hooksPath", "LEFTHOOK=0")


def _is_tokenisable(command: str) -> bool:
    try:
        shlex.split(command, comments=True)
    except ValueError:
        return False
    return True


_gate = HookGateFactory().build()
_event_parser = DefaultHookEventParser(parse_hook_event)


def _build_checker() -> NestedShellScriptGate:
    scanner = ShellCommandScanner(
        token_search=SHELL_TOKENS.search,
        unquote=lambda word: (shlex.split(word) or [""])[0],
        heredoc_reader=ShellHeredocReader(),
    )
    assignments = EnvironmentAssignment()
    environment_policies = (
        LefthookEnvPolicy(
            frozenset({"LEFTHOOK_EXCLUDE", "LEFTHOOK_SKIP"}),
            frozenset({"commit", "push"}),
        ),
        GitConfigEnvPolicy(),
    )
    git_policies = (
        NoVerifyPolicy(_HOOK_SUBCOMMANDS),
        CommitShortNoVerifyPolicy(_COMMIT_VALUE_LETTERS),
        HooksPathPolicy(),
        *environment_policies,
    )
    reader = GitInvocationReader(
        GitOptionReader(_LONG_VALUE_OPTIONS, _SHORT_VALUE_LETTERS),
        assignments,
        _GLOBAL_VALUE_OPTIONS,
    )
    gate = GitHookBypassGate(
        scanner=scanner,
        checks=(
            GitSegmentCheck(reader, git_policies),
            ExportedEnvSegmentCheck(assignments, environment_policies, "commit"),
        ),
        is_tokenisable=_is_tokenisable,
        fallback=SubstringBypassChecker(_FALLBACK_MARKERS),
    )
    return NestedShellScriptGate(
        gate, scanner, ShellScriptReader(_SHELLS), _MAX_NESTING_DEPTH
    )


_coordinator = GitHookGateCoordinator(
    fields=ShellCommandFields({"Bash": "command", "exec_command": "cmd"}),
    checker=_build_checker(),
    gate=_gate,
)


def main(
    coordinator: GitHookGateCoordinator = _coordinator,
    gate: GateHandling = _gate,
    event_parser: HookEventParsing = _event_parser,
) -> None:
    parsed = event_parser.parse(sys.stdin.read())
    if parsed is None:
        gate.allow()
        return
    tool_name, tool_input, _, _, _ = parsed
    coordinator.run(str(tool_name or ""), tool_input)


if __name__ == "__main__":
    main()
