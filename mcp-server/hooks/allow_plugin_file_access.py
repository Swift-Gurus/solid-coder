"""PermissionRequest hook — auto-allow Read/Write/Edit for plugin-owned paths.

Auto-approves:
  - Any file inside ${CLAUDE_PLUGIN_ROOT}                      (plugin source)
  - Any file inside ${CLAUDE_PROJECT_DIR}/.solid_coder/        (plugin output)
  - Any file inside ${CLAUDE_PROJECT_DIR}/.claude/specs/       (project specs, nested)
  - Any file inside ${CLAUDE_PROJECT_DIR}/specs/               (project specs, root-level)
  - Read of recognized spec files in the selected tree or the project's .agents/specs/
"""

import json
import os
import sys
from contextlib import suppress
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from health.config.hc_config_core import read_optional_section
from spec.spec_file_reader import SpecFileReader, parse_spec_query_frontmatter
from spec.spec_root_selection import selected_spec_root_store, spec_session_project
from spec.spec_workspace import SpecWorkspace

PLUGIN_ROOT = Path(
    os.environ.get("CLAUDE_PLUGIN_ROOT", Path(__file__).resolve().parents[2])
)

try:
    event = json.loads(sys.stdin.read())
except (json.JSONDecodeError, ValueError):
    sys.exit(0)

session_id = event.get("session_id", "")
if event.get("hook_event_name") == "SessionEnd":
    if session_id:
        with suppress(OSError):
            selected_spec_root_store().clear(session_id)
    sys.exit(0)

project_dir = os.environ.get("CLAUDE_PROJECT_DIR") or event.get("cwd")
PROJECT_DIR = (
    spec_session_project(Path(project_dir)).absolute() if project_dir else None
)

tool_input = event.get("tool_input", {})
file_path = tool_input.get("file_path") or tool_input.get("path", "")

if not file_path:
    sys.exit(0)

event_directory = Path(event["cwd"]) if event.get("cwd") else Path.cwd()
target = (event_directory / file_path).absolute()


def is_relative_to_safe(path: Path, base: Path) -> bool:
    if not path.is_relative_to(base):
        return False
    try:
        return path.resolve().is_relative_to(base.resolve())
    except (OSError, RuntimeError):
        return False


def is_recognized_project_spec(path: Path, project: Path, session_id: str) -> bool:
    try:
        selected = (
            selected_spec_root_store().read(session_id, project) if session_id else None
        )
        root = selected or project / ".agents" / "specs"
        resolved = path.resolve()
        if selected is not None:
            # A directory alias must address the root itself, not a file or subtree.
            in_scope = resolved.is_relative_to(selected) and any(
                parent.resolve() == selected for parent in path.parents
            )
        else:
            in_scope = is_relative_to_safe(path, root) and resolved.is_relative_to(
                project.resolve()
            )
        if not in_scope or not resolved.is_file():
            return False
        workspace = SpecWorkspace(project, read_optional_section)
        naming = workspace.naming_for(root)
        reader = SpecFileReader(naming, parse_spec_query_frontmatter)
        return reader.accepts(resolved) and bool(reader.read(resolved).get("number"))
    except (OSError, RuntimeError, ValueError):
        return False


is_plugin_file = is_relative_to_safe(target, PLUGIN_ROOT)

is_output_file = False
is_spec_file = False
if PROJECT_DIR is not None and is_relative_to_safe(target, PROJECT_DIR):
    is_output_file = is_relative_to_safe(target, PROJECT_DIR / ".solid_coder")
    is_spec_file = is_relative_to_safe(
        target, PROJECT_DIR / ".claude" / "specs"
    ) or is_relative_to_safe(target, PROJECT_DIR / "specs")

is_home_output_file = is_relative_to_safe(target, Path.home() / ".solid-coder")

is_selected_spec_read = (
    PROJECT_DIR is not None
    and event.get("tool_name") == "Read"
    and is_recognized_project_spec(target, PROJECT_DIR, session_id)
)

behavior = (
    "allow"
    if (
        is_plugin_file
        or is_output_file
        or is_spec_file
        or is_home_output_file
        or is_selected_spec_read
    )
    else "ask"
)
print(
    json.dumps(
        {
            "hookSpecificOutput": {
                "hookEventName": "PermissionRequest",
                "decision": {"behavior": behavior},
            }
        }
    )
)
sys.exit(0)
