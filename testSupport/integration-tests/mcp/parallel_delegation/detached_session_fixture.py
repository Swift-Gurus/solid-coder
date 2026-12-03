"""Stages a configured CLI and observes detached production worker processes."""

import json
import os
import signal
import sys
import time
from pathlib import Path

from parallel_delegation.linked_delegation_case import LinkedDelegationCase

_WORKER = Path(__file__).parent / "fixtures/fixture-3/configured_worker.py"

"""
solid-name: DetachedSessionFixture
solid-category: test-support
solid-spec: [SPEC-080]
solid-description: Configures a controllable session backend and tracks linked workers across MCP process exit.
"""


class DetachedSessionFixture:
    def __init__(
        self,
        home: Path,
        environment,
        *,
        limit: int = 2,
        nested: bool = False,
        native_inner: bool = False,
    ) -> None:
        self.case = LinkedDelegationCase(
            home / "project",
            isolated=True,
            selector="subagent" if native_inner else "session",
            nested=nested,
        )
        project = self.case.project.root
        self.control = project / ".session-fixture"
        self.control.mkdir()
        (self.control / "prepared.json").write_text(
            json.dumps(self.case.project.prepared)
        )
        binaries = home / "bin"
        binaries.mkdir()
        executable = binaries / "claude"
        executable.write_text(f"#!{sys.executable}\n" + _WORKER.read_text())
        executable.chmod(0o755)
        environment.setenv("PATH", f"{binaries}{os.pathsep}{os.environ['PATH']}")
        config = project / ".solid-coder/config.toml"
        config.write_text(
            '[llm]\nbackend = "claude"\ntimeout = 20\n'
            f"[flow_engine]\nmax_parallel_sessions = {limit}\n"
            "[feature_flags]\nflow_plain_text_response = false\n"
        )

    def wait_for_started(self, count: int, timeout: float = 6) -> set[str]:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            started = {path.stem for path in self.control.glob("*.started")}
            if len(started) >= count:
                return started
            time.sleep(0.03)
        raise AssertionError(f"Only {len(started)} detached workers started")

    def start_outer(self) -> str:
        started = self.case.parent.call(
            "flow_start", {"flow": "acceptance-review-outer", "isolated": True}
        )
        run_id = started["run_id"]
        self.case.parent.call(
            "flow_next",
            {
                "run_id": run_id,
                "outputs": {started["steps"][0]["instance_id"]: {"ready": True}},
            },
        )
        return run_id

    def supervisor_id(self) -> int:
        return int((self.case.root / ".session-supervisor.lock").read_text())

    def stop_supervisor(self) -> int:
        pid = self.supervisor_id()
        os.kill(pid, signal.SIGTERM)
        return pid

    def wait_for_replacement(self, original: int) -> None:
        deadline = time.monotonic() + 6
        while time.monotonic() < deadline:
            if self.supervisor_id() != original:
                return
            time.sleep(0.03)
        raise AssertionError("The supervisor did not resume after process exit")

    def wait_for_finished(self, token: str) -> None:
        deadline = time.monotonic() + 8
        while time.monotonic() < deadline:
            if (self.control / f"{token}.finished").exists():
                return
            time.sleep(0.03)
        raise AssertionError("The workflow worker did not finish")

    def release(self, token: str) -> None:
        (self.control / f"{token}.release").touch()

    def finish(self) -> None:
        (self.control / "finish-all").touch()
