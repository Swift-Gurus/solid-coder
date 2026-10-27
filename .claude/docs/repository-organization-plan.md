# Repository organization execution plan

This is a working migration plan, not a replacement for the standing rules in `AGENTS.md`.

## Boundaries

- Preserve existing staged/unstaged work and public MCP tool/workflow contracts.
- Keep unit-testing classifications, prompts, and scoring unchanged during moves. Resume their review from the unit-testing handover after organization.
- Keep documented executable entry points stable unless a move requires updating every manifest and consumer.
- Preserve local fixture ownership; only genuinely shared cases belong in `tests/fixtures/`.
- User restriction: code changes are limited to imports and resource/module paths. Do not change production logic, test assertions, workflow classifications, prompts, or scoring.

## Execution groups

1. Inventory and baseline: record the current test layout, runtime entry points, package whitelist, and non-live test failures before edits.
2. Runtime root: move loose modules into process/subprocess, stdio/incoming/outgoing/framing, RPC, tools/registration/formatting/store, hook handling, CLI, serialization, logging, validation, and spec context packages. Avoid standard-library package-name collisions. Update imports and source-relative paths together.
3. Tests: mirror the moved runtime responsibilities, separate support, relocate workflow-owned tests/fixtures under `tests/workflows/`, and move tests out of shipped runtime/script/skill directories. Update test commands and discovery paths.
4. Dense packages: inventory responsibility groups inside the large `harness` package before deciding moves. Keep existing meaningful subpackages intact; do not apply a blind first-word split.
5. Verify: run non-live groups, focused workflow loading/scoring tests, and installed-package smoke checks. Compare failures with the baseline; resolve regressions before proceeding to another group.
6. Closeout: restore write review if temporarily disabled, verify public package boundaries and no old import/path references, record completed groups and remaining work here and in the handover.

## Distribution observations

`scripts/release-smoke.py` defines a package whitelist. It includes all of `mcp-server`, `skills`, and `workflows`, but not top-level `tests`. Tests currently nested inside runtime and skill folders can therefore be copied into the public package. Moving them into `tests/` requires updating the test tasks and any relative paths.

## Status

- Inventory: 2,105 runtime Python files; 106 loose root modules; over 1,000 modules in `harness`.
- Runtime grouping applied: loose root modules now live under CLI, process/subprocess, stdio, transport, RPC, tool, hooks, diagnostics, serialization, validation, rules, and spec/context packages. Existing executable entry points remain stable.
- The dense `harness` package is grouped by workflow, step, run, rule, collection, metric, aggregate, include, session, and related responsibilities. Existing meaningful subpackages were retained.
- Engine tests moved to `tests/mcp-server/harness/`; workflow rule tests and fixtures moved to `tests/workflows/review/rules/`. Existing workflow test helpers live under `tests/workflows/support/`. Hook-dispatch tests now follow their production folders.
- Public runtime/skill test modules moved under `tests/mcp-server/build/apple/` and `tests/skills/`; repository script tests moved to `tests/scripts/`. Mise and release CI use the new paths.
- Verification: 1,099 engine/workflow tests; 1,435 MCP tests with 4 skips; 171 harness/remaining tests; 264 script tests; 297 Apple/skill/development-skill tests. Total: 3,266 passed, 4 skipped, 361 subtests passed. No live model calls were needed for this structural change.
- Packaged release smoke passed both hosts, all MCP endpoints, hook startups, and invalid-config denial. No test modules remain in the public runtime/skill directories.
- Runtime AST comparisons passed after only import/path transformations: 106 root module entries and 1,101 harness files. An assertion audit across 2,783 Python files found no assertion differences. `git diff --check` passed.
- Pre-move harness/test snapshots and the move manifest are retained in ignored `.solid-coder/.artifacts/maintenance/reorganization/`. Temporary migration scripts were removed. Existing staging was not changed.
- Write review was temporarily disabled for the mechanical migration and restored to its original enabled setting.

## Remaining boundaries

- Resolved search-fixture placement: the user selected root-level `testSupport/`. The seven shared search fixtures now live at `testSupport/shared/search-codebase/`, with all three consumers updated. No exclusion override or search logic change was added. The package whitelist omits `testSupport/`. Root `AGENTS.md` now defines shared versus dedicated support ownership; older support locations have not all been migrated to this newly agreed convention.
- Legacy principle fixtures, including unit-testing fixture 1, retain the `tests/<reference-suffix>/` convention used by discovery. Moving those requires a separately agreed discovery change.
- This pass moves existing modules and support files. It does not extract support declarations from test bodies, redesign the test harness, or change existing discovery algorithms. Further organization must respect the same behavior boundary.
