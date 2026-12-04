"""Discover and query spec files. The default root is .claude/specs/.

Subcommands:
    scan   [--type <type>] [--status <status>] [--no-parent] [--parent <number>] [--specs-root <path>]
               Scan all spec files, output as JSON array.
               --type      Filter to specs of this type only (e.g. epic, feature)
               --status    Filter by status; comma-separated for multiple (e.g. draft, ready, draft,ready)
               --no-parent Filter to specs with no parent (root-level only)
               --parent    Filter to direct children of this spec number

    children <number> [--specs-root <path>]
               Direct children of a spec (one level).

    ancestors <number> [--blocked] [--specs-root <path>]
               All ancestor specs from root down to the given spec (inclusive),
               ordered root → leaf.
               --blocked   Also resolve and append blocked-by specs to the
                           array. Output stays a flat list. Deduplicates by
                           spec number.

    next-number [--specs-root <path>]
               Next available spec number in the configured format.
               Returns {"next": "<number>"}.

Exit codes:
    0 — success
    1 — error (spec not found, etc.)
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "mcp-server"))

from spec.spec_catalog import SpecCatalog
from spec.spec_query_runtime import SpecQueryRuntime, open_spec_query

# ---------------------------------------------------------------------------
# Subcommands
# ---------------------------------------------------------------------------


def cmd_scan(
    catalog: SpecCatalog,
    specs_root: Path,
    filter_type: str | None = None,
    filter_status: str | None = None,
    no_parent: bool = False,
    filter_parent: str | None = None,
) -> None:
    specs = catalog.load(specs_root)
    catalog.add_children(specs)
    if filter_type:
        specs = [s for s in specs if s.get("type") == filter_type]
    if filter_status:
        allowed = {s.strip() for s in filter_status.split(",")}
        specs = [s for s in specs if s.get("status") in allowed]
    if no_parent:
        specs = [s for s in specs if not s.get("parent")]
    if filter_parent:
        specs = [s for s in specs if s.get("parent") == filter_parent]
    print(json.dumps(specs, indent=2))


def cmd_children(catalog: SpecCatalog, specs_root: Path, number: str) -> None:
    specs = catalog.load(specs_root)
    catalog.add_children(specs)
    spec = catalog.find(specs, number)
    if not spec:
        print(json.dumps({"error": "not_found", "message": f"{number} not found"}))
        sys.exit(1)
    children = [s for s in specs if s["number"] in spec.get("children", [])]
    print(json.dumps(children, indent=2))


def cmd_ancestors(
    catalog: SpecCatalog, specs_root: Path, number: str, include_blocked: bool = False
) -> None:
    specs = catalog.load(specs_root)
    spec = catalog.find(specs, number)
    if not spec:
        print(json.dumps({"error": "not_found", "message": f"{number} not found"}))
        sys.exit(1)
    chain = []
    current = spec
    while current:
        chain.append(current)
        parent_num = current.get("parent")
        current = catalog.find(specs, parent_num) if parent_num else None
    chain.reverse()

    if include_blocked:
        seen = {s["number"] for s in chain}
        blocked_by_nums = spec.get("blocked_by") or []
        for num in blocked_by_nums:
            if num not in seen:
                found = catalog.find(specs, num)
                if found:
                    chain.append(found)
                    seen.add(num)

    print(json.dumps(chain, indent=2))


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

    with open_spec_query(Path.cwd(), specs_root_override) as runtime:
        run_query(args, runtime)


def run_query(args: list[str], runtime: SpecQueryRuntime) -> None:
    catalog = runtime.catalog
    specs_root = runtime.root
    subcommand = args[0]
    if subcommand == "scan":
        scan_args = args[1:]
        filter_type = filter_status = filter_parent = None
        no_parent = False
        if "--type" in scan_args:
            i = scan_args.index("--type")
            filter_type = scan_args[i + 1] if i + 1 < len(scan_args) else None
        if "--status" in scan_args:
            i = scan_args.index("--status")
            filter_status = scan_args[i + 1] if i + 1 < len(scan_args) else None
        if "--no-parent" in scan_args:
            no_parent = True
        if "--parent" in scan_args:
            i = scan_args.index("--parent")
            filter_parent = scan_args[i + 1] if i + 1 < len(scan_args) else None
        cmd_scan(
            catalog, specs_root, filter_type, filter_status, no_parent, filter_parent
        )
    elif subcommand == "children":
        if len(args) < 2:
            print("Usage: spec-query.py children <SPEC-NNN>", file=sys.stderr)
            sys.exit(1)
        cmd_children(catalog, specs_root, args[1])
    elif subcommand == "ancestors":
        if len(args) < 2:
            print(
                "Usage: spec-query.py ancestors <SPEC-NNN> [--blocked]", file=sys.stderr
            )
            sys.exit(1)
        include_blocked = "--blocked" in args
        cmd_ancestors(catalog, specs_root, args[1], include_blocked=include_blocked)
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
