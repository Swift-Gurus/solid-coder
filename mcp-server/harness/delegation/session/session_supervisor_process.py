"""Runs the independent linked-session supervisor or a fenced worker."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

_MCP_SERVER = Path(__file__).resolve().parents[3]
_PLUGIN_ROOT = _MCP_SERVER.parent
_CONFIG = _MCP_SERVER / "health/config"
for directory in (_MCP_SERVER, _CONFIG):
    if str(directory) not in sys.path:
        sys.path.insert(0, str(directory))

from harness.delegation.session.session_supervisor_process_factory import (
    SessionSupervisorProcessFactory,
)
from hooks.support.hook_utils import solid_coder_project_dir

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("project", type=Path)
    action = parser.add_subparsers(dest="role", required=True)
    action.add_parser("supervise")
    worker = action.add_parser("work")
    worker.add_argument("delegation_id")
    worker.add_argument("lease_id")
    request = parser.parse_args()
    root = request.root.resolve()
    project = request.project.resolve()
    if root != (solid_coder_project_dir(project) / "runs").resolve():
        raise ValueError(
            "Session process project does not own the supplied run directory"
        )
    factory = SessionSupervisorProcessFactory(_PLUGIN_ROOT, Path(__file__).resolve())
    if request.role == "supervise":
        factory.supervisor(root, project).run(root, project)
    else:
        factory.worker().work(root, project, request.delegation_id, request.lease_id)
