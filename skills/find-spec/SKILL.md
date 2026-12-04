---
name: find-spec
description: Navigate the spec hierarchy interactively, query ancestors, scan specs, or get next available spec number.
argument-hint: <mode> [mode-specific args] [--specs-root <path>]
allowed-tools: Read, Bash, AskUserQuestion
user-invocable: false
---

# find-spec — Spec Hierarchy Navigator

Query the spec tree or drill down interactively. Returns JSON.

## Input

- GATEWAY: ${CLAUDE_PLUGIN_ROOT}/mcp-server/gateway.py
- MODE: $ARGUMENTS[0] — one of `load`, `next-number`, `ancestors`, `scan`, or `navigate`
- SPECS_ROOT: extract optional `--specs-root <path>` before parsing mode-specific arguments. Resolve it against the caller's working directory and append `--specs-root "{SPECS_ROOT}"` to each command below when supplied.
- Arguments per mode:
  - `load`: SPEC_NUMBER = $ARGUMENTS[1], BLOCKED = `--blocked` flag if present — loads ancestor/blocked-by spec content as readable text
  - `next-number`: (no additional arguments)
  - `ancestors`: SPEC_NUMBER = $ARGUMENTS[1], BLOCKED = `--blocked` flag if present in $ARGUMENTS[2]
  - `scan`: SCAN_ARGS = remaining arguments (supports `--type`, `--status`, `--no-parent`, `--parent`)
  - `navigate`: STATUS = $ARGUMENTS[1] (comma-separated statuses), ACTION = $ARGUMENTS[2] (label for select option, defaults to `Select this`)

## Output

| Mode | Output |
|------|--------|
| `load` | Readable text — full content of each ancestor/blocked-by spec file |
| `next-number` | `{"next": "<number>"}` with the configured prefix and padding |
| `ancestors` | JSON array of `{number, feature, type, status, path}`, ordered root → leaf |
| `scan` | JSON array of `{number, feature, type, status, path}` matching filters |
| `navigate` | Single `{number, feature, type, status, path}` |

## Modes

### Mode: load

Loads ancestor and blocked-by spec content as readable text. Use this when you need the full spec content in context (e.g., plan skill Phase 1.2).

- Run:
  ```
  sh ${CLAUDE_PLUGIN_ROOT}/mcp-server/runtime/run-python.sh {GATEWAY} load_spec_context --spec {SPEC_NUMBER} [--blocked]
  ```
- Returns full content of each spec in the chain, with clear separators. No JSON parsing needed.

### Mode: next-number

- Run:
  ```
  sh ${CLAUDE_PLUGIN_ROOT}/mcp-server/runtime/run-python.sh skills/find-spec/scripts/find-spec-query.py next-number
  ```
- Return the JSON result to the caller.

### Mode: ancestors

- Run:
  ```
  sh ${CLAUDE_PLUGIN_ROOT}/mcp-server/runtime/run-python.sh skills/find-spec/scripts/find-spec-query.py ancestors {SPEC_NUMBER} [--blocked]
  ```
- Return the JSON array result to the caller. When `--blocked` is present, blocked-by specs are appended after the ancestor chain.

### Mode: scan

- Run:
  ```
  sh ${CLAUDE_PLUGIN_ROOT}/mcp-server/runtime/run-python.sh skills/find-spec/scripts/find-spec-query.py scan {SCAN_ARGS}
  ```
- Return the JSON array result to the caller. Supports all script scan flags: `--type <type>`, `--status <statuses>`, `--no-parent`, `--parent <number>`.

### Mode: navigate

Enter the interactive drill-down phases below.

## Phases (navigate mode only)

- [ ] 1. **Root level** — run:
  ```
  sh ${CLAUDE_PLUGIN_ROOT}/mcp-server/runtime/run-python.sh skills/find-spec/scripts/find-spec-query.py scan --type epic --no-parent
  ```
  Filter results to STATUS. If empty: report "No specs found matching status filter." and exit with error.
  Present results + "Create new root epic" (if caller supports creation) using AskUserQuestion (`"<number> — <feature> [<status>]"` per option).

- [ ] 2. **Drill down** — repeat until user selects the action or "Create new":
  - Run:
    ```
    sh ${CLAUDE_PLUGIN_ROOT}/mcp-server/runtime/run-python.sh skills/find-spec/scripts/find-spec-query.py scan --parent <current-number>
    ```
    Filter results to STATUS.
  - Present results + `{ACTION}` for current item using AskUserQuestion.
  - If user selects `{ACTION}`: return current item as JSON output.
  - If results are empty: automatically return current item (it is the leaf).
  - Otherwise: update current to selected item and repeat.
