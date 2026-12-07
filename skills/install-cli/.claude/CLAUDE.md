# install-cli — Spec

## Purpose

Installs a stable `solid-coder-build` command (default `~/.local/bin`) that runs the apple-build CLI from the current plugin version, for non-LLM callers (mise `swift:test`, git pre-commit hook). Keeps it pointing at the current version after plugin updates.

## Inputs / Outputs

| Direction | Type | Format | Source / Destination |
|-----------|------|--------|----------------------|
| Input | Bin dir override | env `SOLID_CODER_BIN_DIR` | optional; defaults to `~/.local/bin` |
| Output | Shim script | POSIX sh, mode 755 | `<bin dir>/solid-coder-build` |
| Output | Status lines | stdout | installed path, PATH warning, or refusal reason |

## Connects To

| Direction | Module | Relationship |
|-----------|--------|-------------|
| Runs | `mcp-server/cli_install/install_cli.py` | `install` subcommand via `run-python.sh` |
| Triggered by | `hooks/hooks.json` SessionStart | second entry runs `install_cli.py refresh` |
| Launches | `mcp-server/build/apple/apple_build_cli.py` | the shim execs it through `run-python.sh` |

## Key Design Decisions

- **Explicit install** — nothing is written outside the plugin until the user runs `/install-cli`.
- **Refresh only if ours** — the shim carries an ownership marker and the recorded plugin root. Refresh rewrites it only when it exists, is ours, and records a different root. It never creates the shim, never prints to stdout (SessionStart stdout can reach the session), always exits 0, and logs errors to stderr.
- **Atomic write** — temp file in the same directory, chmod 755, `os.replace`.
- **Not referenced by LLM-facing skills** — LLMs use the apple-build MCP tools.

## Gotchas

- Never overwrite a file at the shim path that lacks the ownership marker: install exits 1 and leaves it untouched.
- The SessionStart hook timeout must match every other hook in `hooks.json` (guarded by `test_hooks_json_timeout.py`).
- The shim bakes in an absolute plugin root; a moved or removed plugin cache breaks it until the next refresh.
