import json
import os
import shutil
import sys
import tempfile
import time
from pathlib import Path

from testSupport.harness.live_review.gate.live_gate_fixture_contracts import (
    LiveGateHookProcessRunning,
)
from testSupport.harness.live_review.gate.live_gate_result_verifying import (
    LiveGateResultVerifying,
)
from testSupport.harness.session.codex_live_session_runner_factory import (
    CodexLiveSessionRunnerFactory,
)

"""
solid-name: LiveGateRequestExecution
solid-category: unit-test
solid-spec: [SPEC-039]
solid-description: Executes live pre-write gate requests and preserves their runtime artifacts.
"""


class LiveGateRequestExecution:
    def __init__(
        self,
        case,
        verification: LiveGateResultVerifying,
        process: LiveGateHookProcessRunning,
    ) -> None:
        self._case = case
        self._verification = verification
        self._process = process

    def run(self) -> None:
        case = self._case
        case.assertions.assertFalse(case.project.review_target.exists())
        case.assertions.assertFalse(
            case.audit.exists(), "Each test must own a fresh audit scope"
        )
        payload = json.dumps(
            {
                "session_id": case.assertions.parent_session_id,
                "hook_event_name": "PreToolUse",
                "cwd": str(case.project.root),
                "tool_name": "Write",
                "tool_input": {
                    "file_path": str(case.project.review_target),
                    "content": case.content,
                },
            }
        )
        (case.artifacts / "hook-input.json").write_text(payload, encoding="utf-8")
        environment = os.environ.copy()
        environment["CLAUDE_PROJECT_DIR"] = str(case.project.root)
        environment["CODEX_WORKSPACE_ROOT"] = str(case.project.root)
        environment["SOLID_CODER_TEST_MODEL_PROFILE"] = str(case.profile.profile_path)
        runtime = None
        capture = None
        if case.llm.backend == "codex":
            runtime = tempfile.TemporaryDirectory(prefix="solid-coder-gate-codex-home-")
            case.assertions.addCleanup(runtime.cleanup)
            capture = CodexLiveSessionRunnerFactory().make_components()
            capture.authentication.link(Path(runtime.name))
            environment["CODEX_HOME"] = runtime.name
        with (
            (case.artifacts / "hook-stdout.json").open("w") as stdout,
            (case.artifacts / "hook-stderr.log").open("w") as stderr,
        ):
            started_at = time.perf_counter()
            try:
                completed = self._process.run(
                    [
                        sys.executable,
                        str(case.PROJECT_ROOT / "mcp-server/hooks/pre_write_gate.py"),
                    ],
                    input=payload,
                    text=True,
                    cwd=case.project.root,
                    env=environment,
                    stdout=stdout,
                    stderr=stderr,
                    timeout=case.llm.timeout + 120,
                    check=False,
                )
            finally:
                (case.artifacts / "hook-elapsed-seconds.txt").write_text(
                    str(time.perf_counter() - started_at),
                    encoding="utf-8",
                )
                if case.audit.exists():
                    shutil.copytree(case.audit, case.artifacts / "audit")
                if runtime is not None:
                    capture.runtime.preserve(Path(runtime.name), case.artifacts)

        self._verification.verify(completed)
