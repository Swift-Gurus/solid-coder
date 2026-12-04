"""Build and update spec files.

Subcommands:
    types
               Return the list of valid spec types as JSON.

    statuses
               Return the list of valid spec statuses as JSON.

    resolve-path <type> <number> <slug> [--parent <number>] [--specs-root <path>]
               Return the output file path for a new spec.
               Every spec folder contains a spec file and optional resources/.
               Path depends on parent type:
                 - Root epic (no parent)       → .claude/specs/SPEC-N-slug/<filename>
                 - Child epic (under epic)     → {parent}/SPEC-N-slug/<filename>
                 - feature (under epic)        → {parent}/features/SPEC-N-slug/<filename>
                 - subtask (under feature)     → {parent}/subtasks/SPEC-N-slug/<filename>
                 - subtask (under epic)        → {parent}/features/subtasks/SPEC-N-slug/<filename>
                 - bug (under feature)         → {parent}/bugs/SPEC-N-slug/<filename>
                 - bug (under epic)            → {parent}/features/bugs/SPEC-N-slug/<filename>

    next-number [--specs-root <path>]
               Return the next available spec number as {"next": "<number>"}.

    update-status <number> <new-status> [--specs-root <path>]
               Write new status to spec file, then propagate up the hierarchy.
               Propagation rules:
                 - All siblings ready  → parent becomes ready
                 - All siblings done   → parent becomes done
               Returns {"modified": [<paths>]}.

Exit codes:
    0 — success
    1 — error (invalid status, spec not found, blocked by draft children, etc.)
"""

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "mcp-server"))

from spec.spec_catalog import SpecCatalog
from spec.spec_naming import SpecNaming
from spec.spec_query_runtime import SpecQueryRuntime, open_spec_query

VALID_STATUSES = ["draft", "ready", "in-progress", "done"]
VALID_TYPES = ["bug", "feature", "epic", "subtask"]
STATUS_RANK = {"draft": 0, "ready": 1, "in-progress": 2, "done": 3}


# ---------------------------------------------------------------------------
# Frontmatter parsing / writing
# ---------------------------------------------------------------------------


def write_status(file_path: Path, new_status: str) -> None:
    content = file_path.read_text(encoding="utf-8")
    updated = re.sub(
        r"^(status:\s*).*$",
        lambda m: f"{m.group(1)}{new_status}",
        content,
        count=1,
        flags=re.MULTILINE,
    )
    if updated == content:
        updated = re.sub(
            r"^(number:\s*.+)$",
            lambda m: f"{m.group(1)}\nstatus: {new_status}",
            content,
            count=1,
            flags=re.MULTILINE,
        )
    file_path.write_text(updated, encoding="utf-8")


# ---------------------------------------------------------------------------
# Subcommands
# ---------------------------------------------------------------------------


def cmd_types() -> None:
    print(json.dumps(VALID_TYPES))


def cmd_statuses() -> None:
    print(json.dumps(VALID_STATUSES))


def cmd_resolve_path(
    catalog: SpecCatalog,
    naming: SpecNaming,
    specs_root: Path,
    spec_type: str,
    number: str,
    slug: str,
    parent_number: str | None,
) -> None:
    if spec_type not in VALID_TYPES:
        print(
            json.dumps(
                {
                    "error": "invalid_type",
                    "message": f"'{spec_type}' must be one of: {', '.join(VALID_TYPES)}",
                }
            )
        )
        sys.exit(1)

    folder_name = f"{number}-{slug}"

    if spec_type == "epic" and not parent_number:
        path = specs_root / folder_name
    else:
        if not parent_number:
            print(
                json.dumps(
                    {
                        "error": "missing_parent",
                        "message": f"--parent is required for type '{spec_type}'",
                    }
                )
            )
            sys.exit(1)
        specs = catalog.load(specs_root)
        parent = catalog.find(specs, parent_number)
        if not parent:
            print(
                json.dumps(
                    {
                        "error": "not_found",
                        "message": f"parent {parent_number} not found",
                    }
                )
            )
            sys.exit(1)
        parent_folder = Path(parent["path"]).parent
        parent_type = parent.get("type", "")
        if spec_type == "epic":
            path = parent_folder / folder_name
        elif spec_type == "feature":
            path = parent_folder / "features" / folder_name
        elif spec_type == "subtask":
            if parent_type == "feature":
                path = parent_folder / "subtasks" / folder_name
            else:
                path = parent_folder / "features" / "subtasks" / folder_name
        elif spec_type == "bug":
            if parent_type == "feature":
                path = parent_folder / "bugs" / folder_name
            else:
                path = parent_folder / "features" / "bugs" / folder_name

    print(json.dumps({"path": str(path / naming.filename_for(number))}))


def cmd_update_status(
    catalog: SpecCatalog, specs_root: Path, number: str, new_status: str
) -> None:
    if new_status not in set(VALID_STATUSES):
        print(
            json.dumps(
                {
                    "error": "invalid_status",
                    "message": f"'{new_status}' must be one of: {', '.join(VALID_STATUSES)}",
                }
            )
        )
        sys.exit(1)

    specs = catalog.load(specs_root)
    catalog.add_children(specs)
    spec = catalog.find(specs, number)
    if not spec:
        print(json.dumps({"error": "not_found", "message": f"{number} not found"}))
        sys.exit(1)

    draft_children = [
        catalog.find(specs, n)
        for n in spec.get("children", [])
        if (s := catalog.find(specs, n)) and s["status"] == "draft"
    ]
    draft_children = [c for c in draft_children if c]
    if draft_children and STATUS_RANK.get(new_status, 0) > STATUS_RANK["draft"]:
        print(
            json.dumps(
                {
                    "error": "blocked_by_draft_children",
                    "message": f"Cannot set {number} to '{new_status}': {len(draft_children)} child spec(s) are still draft.",
                    "draft_children": [
                        {
                            "number": c["number"],
                            "feature": c["feature"],
                            "path": c["path"],
                        }
                        for c in draft_children
                    ],
                }
            )
        )
        sys.exit(1)

    modified = []
    write_status(Path(spec["path"]), new_status)
    spec["status"] = new_status
    modified.append(spec["path"])

    current = spec
    while current.get("parent"):
        parent = catalog.find(specs, current["parent"])
        if not parent:
            break
        siblings = [
            s for n in parent.get("children", []) if (s := catalog.find(specs, n))
        ]
        sibling_statuses = {s["status"] for s in siblings}
        if sibling_statuses and all(s == "done" for s in sibling_statuses):
            if parent["status"] != "done":
                write_status(Path(parent["path"]), "done")
                parent["status"] = "done"
                modified.append(parent["path"])
        elif sibling_statuses and all(s in ("ready", "done") for s in sibling_statuses):
            if parent["status"] == "draft":
                write_status(Path(parent["path"]), "ready")
                parent["status"] = "ready"
                modified.append(parent["path"])
        else:
            break
        current = parent

    print(json.dumps({"modified": modified}, indent=2))


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------


def main() -> None:
    args = sys.argv[1:]

    specs_root_override: str | None = None
    if "--specs-root" in args:
        idx = args.index("--specs-root")
        if idx + 1 < len(args):
            specs_root_override = args[idx + 1]
            args = args[:idx] + args[idx + 2 :]

    if not args:
        print(__doc__, file=sys.stderr)
        sys.exit(1)

    subcommand = args[0]
    if subcommand == "types":
        cmd_types()
    elif subcommand == "statuses":
        cmd_statuses()
    else:
        with open_spec_query(Path.cwd(), specs_root_override) as runtime:
            run_query(args, runtime)


def run_query(args: list[str], runtime: SpecQueryRuntime) -> None:
    catalog = runtime.catalog
    specs_root = runtime.root
    subcommand = args[0]
    if subcommand == "resolve-path":
        if len(args) < 4:
            print(
                "Usage: spec-query.py resolve-path <type> <SPEC-NNN> <slug> [--parent <SPEC-NNN>]",
                file=sys.stderr,
            )
            sys.exit(1)
        parent_num: str | None = None
        remaining = args[1:]
        if "--parent" in remaining:
            i = remaining.index("--parent")
            if i + 1 < len(remaining):
                parent_num = remaining[i + 1]
                remaining = remaining[:i] + remaining[i + 2 :]
        cmd_resolve_path(
            catalog,
            runtime.naming,
            specs_root,
            remaining[0],
            remaining[1],
            remaining[2],
            parent_num,
        )
    elif subcommand == "update-status":
        if len(args) < 3:
            print(
                "Usage: spec-query.py update-status <SPEC-NNN> <new-status>",
                file=sys.stderr,
            )
            sys.exit(1)
        cmd_update_status(catalog, specs_root, args[1], args[2])
    elif subcommand == "next-number":
        print(json.dumps(runtime.next_number()))
    else:
        print(f"Error: unknown subcommand '{subcommand}'", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        print(json.dumps({"error": "invalid_specs", "message": str(error)}))
        print(error, file=sys.stderr)
        sys.exit(1)
