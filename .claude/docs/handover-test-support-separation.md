# Test support separation — 2026-10-28

## Current checkpoint — moves applied

The user explicitly authorized temporarily disabling write review for this moving/restructure task. It was disabled only while applying the verified relocation patch, then restored to code_review_on_write_enabled = true BEFORE offline tests. Keep it enabled now.

- Corrected v7 plan applied: 197 file relocations, plus deletion of the empty old harness test initializer and obsolete Git fixture re-export. Actual tests now mirror their owners under tests/; reusable support is under testSupport/. Old tests/workflows/review/support, tests/harness/tests, tests/mcp-server/hooks/support and tests/mcp-server/harness/support directories were removed, including stale caches.
- All 306 planned files match their expected import/path-only output, apart from an added final newline in code_unit_extractor_test_base.py. All 32 public workflow assets retain their pre-move hashes. No assertion, classification, scoring, fixture expectation or prompt changes.
- Collection succeeds with the same 3337 offline cases. Default Codex collection selects four gate cases; srp/fixture-1 selects one debug case. These were collection-only and started no models.
- First full offline run: 3332 passed, 4 skipped, 373 subtests passed; one standalone Git-hook probe failed because its qualified testSupport import needed repository root on sys.path. Fixed ONLY that bootstrap path in testSupport/harness/git/linked_worktree_hook.py with review enabled. All three focused Git regression tests pass afterward.
- Final full offline rerun PASSED: **3333 passed, 4 skipped, 373 subtests passed in 164.29s**. No test processes remain running. git diff --check passes and review is enabled. No live model tests ran.
- tests/README.md now describes the separated trees and uses pytest tests/harness rather than obsolete nested unittest discovery.

The blocked/unwritten planning history below is historical; current state is above.

User authorization: finish organization; move support classes into root testSupport, keep tests separate and mirror ownership; imports and location-dependent paths only; no logic or prompt changes; run offline tests; no live runs. Read root AGENTS.md and tests/AGENTS.md.

Baseline before this move: 3333 offline tests passed, 4 skipped, 373 subtests passed. All 32 public workflow assets have baseline hashes in the in-session migration inventory. Preserve unrelated work and the other task's Git isolation changes on codex/fix/sg-na/git-fixture-isolation.

Inventory initially found 198 file moves (support plus mirrored test relocations). Cell 164 was REJECTED by the mandatory write review; the atomic relocation patch was NOT written. Review demanded many pre-existing metadata and class refactors, including splitting TestSwiftUIValidationFlow and legacy harness classes. These are outside the explicit imports-only restriction. The user has been asked through request_user_input_async whether to temporarily pause write review ONLY for verified structural moves/imports, restore it immediately afterward, and run offline tests; or stop and inspect findings. Await explicit answer. Do not disable review or apply dependent edits without that authorization. No relocation or offline test run has happened yet; only this handover was added.

Planned owners:
- testSupport/harness/{session,workflow,profiles,principle,review_comparison,codex/transcript,codex_protocol,evidence,mcp,live_selection,live_review/{gate,assertions}}.
- testSupport/workflows/review/{expectations,validation,rules/dry}.
- Existing testSupport/integration-tests/mcp/<boundary>/ for reusable boundary/benchmark bases and their models.
- Existing testSupport/mcp-server owning folders for remaining builders, contexts and doubles.
- Actual harness test bodies move from tests/harness/tests to tests/harness/<owner>; tests for shared Git fixtures mirror tests/shared/git_fixture.

Functions store keys: organisation_moves (initial 198 mapping), organisation_generated_v7 (CORRECTED and AST-verified plan: 306 patches, 197 moves; excludes the empty initializer move), organisation_generator_v7 (read-only reproducible corrected planner), organisation_generated and organisation_move_patch (OBSOLETE rejected patch; do NOT apply). The v7 plan includes correct MCP support search paths and root/PYTHONPATH/bootstrap changes. Its normalized AST proof excludes only imports, location-dependent paths and sys.path/PYTHONPATH import configuration. Public hashes and per-file expected hashes are in its inventory. Before applying v7, append deletion of the empty tests/harness/tests/__init__.py; do not create tests/harness/__init__.py. Also remove the obsolete tests/git_working_tree_fixture.py re-export after all consumers use the canonical shared class. Planner only reads files and emits JSON patches; all mutations use apply_patch. Do not print full source inventories or hook-input.json; they are huge.

Important fixes identified AFTER cell 164 started; its patch MUST NOT be treated as final even if review succeeds:
1. The manual PYTHONPATH change replaced a substring on BOTH minus and plus lines in the patch. The minus line now has an added dot path that is absent from the real file, so apply_patch should fail atomically at verification. Regenerate/fix this before retrying; never modify removed/context lines to introduce additions.
2. Do not move the EMPTY tests/harness/tests/__init__.py into tests/harness/__init__.py. That creates a regular harness package and shadows production's namespace harness. Remove this move, delete the empty old initializer instead.
3. Production rules/, scoring/, findings/ have regular __init__.py packages, so they cannot merge testSupport namespace modules. Generator v6 maps support modules under those owners to unique bare module names instead. Add their owning support paths to test import bootstrap: testSupport/mcp-server/rules/dry, scoring/configuration, scoring, findings/submission. Source/extractors, hooks and harness are namespace packages and can use their existing merged paths.
4. Add repository root to standalone tests/run_principle_tests.py import bootstrap (the patch replacement may not have included its for-loop context), root tests/conftest.py and pytester PYTHONPATH. Add testSupport/integration-tests/mcp to test bootstrap for boundary-owner module imports. Inline pytester conftest plugin strings must reference testSupport.harness.live_selection.pytest_plugin.
5. Generator fixes already made: root index is len(relative file path parts)-1; bare strings such as interfaces/models are NOT module names and must stay unchanged; only qualified import/mock module strings and known paths are rewritten. Static path evaluation compares old locations with mapped new locations and adjusts anchors only where required. Normalized AST hashes compare old mapped paths to new paths without mapping the latter again, since old/new directory names overlap.

Next: finish/correct moves, resolve import/path failures only, verify normalized function/assertion bodies and public workflow hashes, scan for remaining support under tests and stale references, run focused then full offline tests with local Swift tooling access, collection only for default/debug selection, update this handover. Do not refactor logic to satisfy new review findings without touching base with user: imports-only restriction is explicit.
