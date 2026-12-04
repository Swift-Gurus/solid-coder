"""Installs a controllable configured worker for a detached session test."""

import json
import os
import sys
from pathlib import Path

from pytest import MonkeyPatch

_WORKER = Path(__file__).parent / "fixtures/fixture-3/configured_worker.py"

"""
solid-name: DetachedWorkerInstallation
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Installs the controllable session backend for a detached workflow test.
"""


class DetachedWorkerInstallation:
    def install(
        self,
        home: Path,
        project: Path,
        prepared: dict,
        limit: int,
        environment: MonkeyPatch,
    ) -> Path:
        control = project / ".session-fixture"
        control.mkdir()
        (control / "prepared.json").write_text(json.dumps(prepared))
        binaries = home / "bin"
        binaries.mkdir()
        executable = binaries / "claude"
        executable.write_text(f"#!{sys.executable}\n" + _WORKER.read_text())
        executable.chmod(0o755)
        environment.setenv("PATH", f"{binaries}{os.pathsep}{os.environ['PATH']}")
        (project / ".solid-coder/config.toml").write_text(
            '[llm]\nbackend = "claude"\ntimeout = 20\n'
            f"[flow_engine]\nmax_parallel_sessions = {limit}\n"
            "[feature_flags]\nflow_plain_text_response = false\n"
        )
        return control
