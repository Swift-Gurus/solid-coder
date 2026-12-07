"""Hook-contract tests for prevent_git_hook_bypass.py (stdin JSON in, decision JSON out)."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from git_hook_gate_fixture import GitHookGateFixture

BLOCKED = [
    "git commit --no-verify -m x",
    "git commit -m x --no-verify",
    "git push --no-verify",
    "git push origin main --no-verify",
    "git merge --no-verify topic",
    "git rebase --no-verify main",
    "git cherry-pick --no-verify abc",
    "git am --no-verify patch.mbox",
    "git commit --no-ver -m x",
    "git commit -n -m x",
    "git commit -an",
    "git commit -nm 'msg'",
    "git commit -m msg -n",
    "git -C sub commit --no-verify",
    "git add . && git commit --no-verify -m x",
    "git add .; git commit -n",
    "make test || git commit -n -m x",
    "echo hi | git commit --no-verify",
    "git add .\ngit commit -n -m x",
    "LEFTHOOK=0 git commit -m x",
    "LEFTHOOK=false git push",
    "env LEFTHOOK=0 git commit -m x",
    "LEFTHOOK_EXCLUDE=lint git commit -m x",
    "LEFTHOOK_SKIP=test git push",
    "git -c core.hooksPath=/dev/null commit -m x",
    "git -c core.hooksPath=.nohooks status",
    "git config core.hooksPath /dev/null",
    "git config --global core.hooksPath /dev/null",
    "git config --local core.hooksPath x",
    "git config --unset core.hooksPath",
    "export LEFTHOOK=0",
    "export LEFTHOOK=false && git commit -m x",
    "export LEFTHOOK_EXCLUDE=lint",
    "export LEFTHOOK_SKIP=test; git push",
    "export GIT_CONFIG_PARAMETERS=\"'core.hooksPath=/dev/null'\"",
    "export GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=core.hooksPath GIT_CONFIG_VALUE_0=/dev/null",
    "GIT_CONFIG_KEY_0=core.hooksPath GIT_CONFIG_VALUE_0=/dev/null git commit -m x",
    "GIT_CONFIG_PARAMETERS=\"'core.hooksPath=/dev/null'\" git commit -m x",
    'sh -c "git commit --no-verify -m x"',
    "bash -lc 'LEFTHOOK=0 git commit -m x'",
    'zsh -ec "git commit -n -m x"',
    'dash -c "git push --no-verify"',
    'eval "git commit --no-verify -m x"',
    "eval git commit --no-verify -m x",
    "bash -l -c 'git config core.hooksPath /dev/null'",
    "sh -c \"bash -c 'git commit --no-verify'\"",
    "sh -c 'export LEFTHOOK=0'",
    "git commit -m 'unbalanced --no-verify",
    'git config core.hooksPath "/dev/null',
]

ALLOWED = [
    'git commit -m "fix things"',
    'git commit -am "msg"',
    'git commit -m "mention --no-verify here"',
    'git commit -m "-n fix"',
    "git commit -m -n",
    'git commit -F msg.txt -m "x"',
    "git push -n",
    "git push --dry-run",
    "git config --get core.hooksPath",
    "git config core.hooksPath",
    "git log --oneline",
    "git status",
    "ls -la",
    "LEFTHOOK_EXCLUDE=lint make test",
    "LEFTHOOK=1 git commit -m x",
    "git -C sub commit -m x",
    "git add . && git commit -m x",
    "echo --no-verify",
    "git commit -m 'unbalanced",
    "export LEFTHOOK=1",
    "export PATH=$PATH:/usr/local/bin",
    "export GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=user.name GIT_CONFIG_VALUE_0=x",
    "GIT_CONFIG_PARAMETERS=\"'user.name=x'\" git commit -m x",
    'sh -c "git commit -m ok"',
    "bash -lc 'git status && ls'",
    'eval "echo hi"',
    "bash script.sh --no-verify",
    "git merge -n topic",
    "git am -n patch.mbox",
]


class TestPreventGitHookBypass(unittest.TestCase):
    def setUp(self):
        self.fixture = GitHookGateFixture()

    def test_blocked_commands_are_denied_for_bash_and_exec_command(self):
        for tool in ("Bash", "exec_command"):
            for command in BLOCKED:
                with self.subTest(tool=tool, command=command):
                    decision = self.fixture.decision(tool, command)
                    self.assertIsNotNone(decision)
                    self.assertEqual(decision["permissionDecision"], "deny")
                    reason = decision["permissionDecisionReason"]
                    self.assertTrue(
                        reason.startswith(
                            "[git-hook-gate] Skipping git hooks is not allowed: "
                        )
                    )
                    self.assertTrue(
                        reason.endswith(
                            "Fix the failures the hook reports and commit again."
                        )
                    )

    def test_allowed_commands_produce_no_decision(self):
        for tool in ("Bash", "exec_command"):
            for command in ALLOWED:
                with self.subTest(tool=tool, command=command):
                    self.assertIsNone(self.fixture.decision(tool, command))

    def test_other_tools_are_ignored(self):
        self.assertIsNone(self.fixture.decision("Read", "git commit --no-verify"))

    def test_invalid_stdin_is_allowed(self):
        completed = self.fixture.run_raw("not json")
        self.assertEqual(completed.returncode, 0)
        self.assertEqual(completed.stdout.strip(), "")


if __name__ == "__main__":
    unittest.main()
