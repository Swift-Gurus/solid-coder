# code — SOLID-Compliant Coding Skill

## Description

User-invocable skill that writes or modifies code with principle rules loaded as active constraints. It commits each completed item on the current branch.

## Input

- `$ARGUMENTS[0]` — MODE: `refactor`, `implement`, or `code` (default).
- `refactor`: `PLANS_DIR` (directory of `.plan.json` files), `OUTPUT_ROOT`.
- `implement`: `PLAN_DIR` (directory of chunk files `01-plan.json`, `02-plan.json`, ...).
- `code`: a spec file path, an inline prompt, or both.

## Output

- Source and test files created or modified.
- Commits on the current branch, one per completed item (plan item in `implement`, plan file in `refactor`, coherent change in `code`).
- Final report: files touched, commits (short SHA + subject), summary of design decisions.

## Connects To

- `implement` and `refactor` launch it through `code-agent`.
- Uses `create-type` for naming and file organization, and the docs/pipeline MCP tools for rules, patterns, and codebase search.

## Design Decisions

- **Commit per item** — hooks verify each commit, so verification is deterministic and not left to the agent. This replaces the old "write everything, then build once" gate.
- **No branch handling** — the skill commits on whatever branch it is on; `/implement` creates the feature branch, and manual runs leave it to the user.
- **Commit only when green** — a red TDD test is never committed; the per-file self-check runs first.
- **Explicit staging** — `git add <paths>` for the item's files only; never `git add -A`, never unrelated pre-existing changes.
- **Never push** — publishing is the user's decision.
- **UI tests stay in Phase 5** — unit-level checks are covered by per-item commits; UI tests run at the end.

## Gotchas

- `/implement` saves a `git-marker.json` before coding; its safety review runs `changes --since <folder>` (the committed range marker..HEAD), since this skill commits its work.
- A rejected commit is fixed and retried, including pre-existing failures. After 3 failed attempts on one item the skill stops and reports the hook output, the item, and what it tried.
