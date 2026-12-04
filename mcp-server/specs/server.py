"""solid-coder specs MCP server — spec file operations for subagents.

MCP tools:
  parse_spec        — parse YAML frontmatter from a spec file
  query_specs       — navigate spec hierarchy (scan, children, ancestors, next-number)
  load_spec_context — load full ancestor chain content as readable text

Direct callers can update spec status and propagate changes up the hierarchy.

"""

import sys
from pathlib import Path

SERVER_DIR = Path(__file__).resolve().parent
MCP_DIR = SERVER_DIR.parent
PLUGIN_ROOT = MCP_DIR.parent
SKILLS_ROOT = PLUGIN_ROOT / "skills"

FIND_SPEC_SCRIPT = SKILLS_ROOT / "find-spec" / "scripts" / "find-spec-query.py"
BUILD_SPEC_SCRIPT = SKILLS_ROOT / "build-spec" / "scripts" / "build-spec-query.py"

sys.path.insert(0, str(MCP_DIR))
from health.config.hc_config_core import read_optional_section
from hooks.support.hook_utils import (
    SubprocessAdapter,
    SubprocessError,
    SubprocessJsonRunner,
)
from spec import parse_frontmatter
from spec.context.spec_ancestry_retriever import SpecAncestryRetriever
from spec.spec_file_reader import SPEC_ID_FIELDS, SpecFileReader
from spec.spec_root_selection import record_spec_root
from spec.spec_workspace import SpecWorkspace
from transport.mcp_server_factory import MCPServerFactory

_ENABLED_MCP_TOOLS = frozenset({"parse_spec", "query_specs", "load_spec_context"})
_SPECS_ROOT_PROPERTY = {
    "type": "string",
    "description": "Override the spec tree root. Relative paths are resolved from the working directory.",
}
server = MCPServerFactory().build(
    "solid-coder-specs", "1.0.0", enabled_tools=_ENABLED_MCP_TOOLS
)

_json_runner = SubprocessJsonRunner(SubprocessAdapter())


def _run_json_tool(cmd: list):
    """Run a command and return the decoded result or an error message."""
    try:
        return _json_runner.run(cmd)
    except SubprocessError as e:
        return f"Error: {e}"


def _parse_frontmatter_or_error(file_path: Path, specs_root: str | None):
    workspace = SpecWorkspace(Path.cwd(), read_optional_section)
    try:
        root = workspace.root(specs_root, spec_file=file_path).resolve()
        source = file_path.resolve()
        anchor = root if specs_root or source.is_relative_to(root) else source.parent
        reader = SpecFileReader(workspace.naming_for(anchor), _parse_frontmatter)
        if reader.accepts(file_path):
            return reader.read(file_path), None
        if file_path.suffix == ".md":
            return _parse_frontmatter(file_path), None
        return None, f"{file_path} does not match any recognized spec filename"
    except (OSError, RuntimeError, ValueError) as error:
        return None, str(error)


def _parse_frontmatter(file_path: Path) -> dict:
    return parse_frontmatter.parse(str(file_path), text_fields=SPEC_ID_FIELDS)


# ---------------------------------------------------------------------------
# Tool: parse_spec
# ---------------------------------------------------------------------------


@server.tool(
    name="parse_spec",
    description=(
        "Parse YAML frontmatter from a spec file. "
        "Returns JSON with all frontmatter fields including number, type, status, parent, blocked-by."
    ),
    input_schema={
        "type": "object",
        "properties": {
            "file_path": {
                "type": "string",
                "description": "Absolute path to the spec file.",
            },
            "specs_root": _SPECS_ROOT_PROPERTY,
        },
        "required": ["file_path"],
    },
)
def parse_spec(file_path, specs_root: str | None = None):
    p = Path(file_path)
    if not p.is_file():
        return f"File not found: {file_path}. Use `/build-spec` to create a spec file."
    fm, err = _parse_frontmatter_or_error(p, specs_root)
    if err is not None:
        return f"Error reading spec file: {err}"
    if "number" not in fm:
        return (
            f"Frontmatter in {file_path} is missing the required `number` field. "
            "Use `/build-spec` to generate a properly structured spec."
        )
    if specs_root:
        directory = Path.cwd()
        root = SpecWorkspace(directory, read_optional_section).root(specs_root)
        if p.resolve().is_relative_to(root):
            record_spec_root(directory, root)
    return fm


# ---------------------------------------------------------------------------
# Tool: query_specs
# ---------------------------------------------------------------------------


@server.tool(
    name="query_specs",
    description=(
        "Navigate the spec hierarchy. "
        "Actions: scan, children, ancestors, next-number, types, statuses, resolve-path."
    ),
    input_schema={
        "type": "object",
        "properties": {
            "action": {
                "type": "string",
                "enum": [
                    "scan",
                    "children",
                    "ancestors",
                    "next-number",
                    "types",
                    "statuses",
                    "resolve-path",
                ],
                "description": "Which query to run.",
            },
            "args": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Arguments for the action (e.g. ['SPEC-042'] for children/ancestors, or filter flags for scan).",
            },
            "specs_root": _SPECS_ROOT_PROPERTY,
        },
        "required": ["action"],
    },
)
def query_specs(action, args=None, specs_root: str | None = None):
    args = list(args or [])
    script = (
        FIND_SPEC_SCRIPT
        if action in ("scan", "children", "ancestors", "next-number")
        else BUILD_SPEC_SCRIPT
    )
    root_args = []
    if specs_root:
        while "--specs-root" in args:
            index = args.index("--specs-root")
            del args[index : index + 2]
        root_args = ["--specs-root", specs_root]
    return _run_json_tool([sys.executable, str(script), action, *root_args, *args])


def _query_ancestry(
    spec_number: str, blocked: bool, specs_root: str | None
) -> list[dict]:
    arguments = [spec_number]
    if blocked:
        arguments.append("--blocked")
    specs = query_specs("ancestors", arguments, specs_root)
    if isinstance(specs, str) and specs.startswith("Error:"):
        raise RuntimeError(specs.removeprefix("Error: "))
    return specs if isinstance(specs, list) else []


spec_ancestry = SpecAncestryRetriever(
    _query_ancestry, lambda path: Path(path).read_text(encoding="utf-8")
)


# ---------------------------------------------------------------------------
# Tool: load_spec_context
# ---------------------------------------------------------------------------


def _resolve_spec_number(spec_number, file_path, specs_root):
    """Returns (spec_number, error_message)."""
    if not spec_number and not file_path:
        return None, "Error: either spec_number or file_path is required."
    if file_path and not spec_number:
        fm, err = _parse_frontmatter_or_error(file_path, specs_root)
        if err is not None:
            return None, f"Error parsing spec frontmatter: {err}"
        spec_number = fm.get("number")
        if not spec_number:
            return None, f"Error: no 'number' field found in frontmatter of {file_path}"
    return spec_number, None


def _format_spec_context(spec_number, specs):
    sep = "=" * 60
    lines = [sep, f"  SPEC CONTEXT: {spec_number} ({len(specs)} specs)", sep]
    for s in specs:
        number = s.get("number", "?")
        feature = s.get("feature", "")
        status = s.get("status", "")
        lines.append(f"\n--- {number} — {feature} [{status}] ---\n")
        if content := s.get("content"):
            lines.append(content)
        lines.append("")
    lines.append(sep)
    return "\n".join(lines)


@server.tool(
    name="load_spec_context",
    description=(
        "Load the full ancestor chain for a spec as readable text. "
        "Pass either spec_number (e.g. 'SPEC-042') or file_path to a spec file — "
        "if file_path is given the spec number is parsed from its frontmatter automatically. "
        "Pass blocked=true to also include blocked-by specs."
    ),
    meta={"anthropic/maxResultSizeChars": 1000000},
    input_schema={
        "type": "object",
        "properties": {
            "spec_number": {
                "type": "string",
                "description": "Spec number, e.g. 'SPEC-042'. Either this or file_path is required.",
            },
            "file_path": {
                "type": "string",
                "description": "Absolute path to a spec file. Spec number is parsed from its frontmatter.",
            },
            "blocked": {
                "type": "boolean",
                "description": "Also include blocked-by specs.",
            },
            "specs_root": _SPECS_ROOT_PROPERTY,
        },
    },
)
def load_spec_context(
    spec_number=None, file_path=None, blocked=False, specs_root: str | None = None
):
    path = Path(file_path) if file_path else None
    spec_number, err = _resolve_spec_number(spec_number, path, specs_root)
    if err is not None:
        return err
    if path is not None and specs_root is None:
        specs_root = str(
            SpecWorkspace(Path.cwd(), read_optional_section).root(None, spec_file=path)
        )
    try:
        specs = spec_ancestry.retrieve(spec_number, blocked, specs_root)
    except RuntimeError as error:
        return f"Error: {error}"
    if not specs:
        return f"No ancestors found for {spec_number}."
    return _format_spec_context(spec_number, specs)


# ---------------------------------------------------------------------------
# Tool: update_spec_status
# ---------------------------------------------------------------------------


@server.tool(
    name="update_spec_status",
    description=(
        "Update a spec's status and propagate changes up the hierarchy. "
        "Valid statuses: draft, ready, in-progress, done, blocked."
    ),
    input_schema={
        "type": "object",
        "properties": {
            "spec_number": {
                "type": "string",
                "description": "Spec number, e.g. 'SPEC-042'.",
            },
            "status": {
                "type": "string",
                "description": "New status value.",
            },
            "specs_root": _SPECS_ROOT_PROPERTY,
        },
        "required": ["spec_number", "status"],
    },
)
def update_spec_status(spec_number, status, specs_root: str | None = None):
    return query_specs("update-status", [spec_number, status], specs_root)


if __name__ == "__main__":
    server.run()
