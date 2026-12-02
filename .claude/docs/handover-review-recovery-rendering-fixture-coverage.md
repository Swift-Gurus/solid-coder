# Review recovery, rendering and fixture coverage

## Scope and constraints

Current task: remove the rejected per-source live-test expansion. Keep write review enabled and follow its findings. No further live runs, classification prompt/scoring changes, staging or commits are authorized for this correction. Preserve unrelated SPEC-076/SPEC-078 drafts and the existing guard changes in this working tree.

## Current correction: one hook request per case

- The user rejected the whole-fixture request loop described below. Supporting files are project context, not separate prospective-write requests. The default contract is four hook invocations: two fixtures across legacy and aggregate flow-engine modes.
- Removed the target planner, component preparation, preparation-role container and execution loop. The existing execution factory now returns the single-request executor directly. Project/profile/artifact preparation, request capture and result verification remain separated and reused.
- Removed per-source expectation entries and the corresponding schema/state/contracts. Restored the seven-rule coverage assertion for each review; the known compliant-fixture ISP coverage gap remains visible rather than being hidden by accumulated coverage from extra requests.
- Replaced the incorrect boundary regression with the single-write contract. It checks both fixtures/modes and verification failure: one request, exact primary content/path, complete supporting context, absent unwritten target and preserved timing/artifacts. Before the correction all eight subcases failed; after it 58 affected offline tests and eight subcases passed. Collection selects exactly four default cases.
- Final correction validation: the offline harness suite passed 242 tests and 25 subtests; Ruff lint and formatting passed across 62 harness/test files, and whitespace checks passed. One existing assertion-rewrite warning remains. The standing test conventions now explicitly require one hook invocation per default case. Review remains enabled; no live rerun, staging or commit was performed for this correction.
- The user authorized a Codex live run on November 5, then requested it stop for investigation. It is stopped and no review subprocesses remain. Three cases completed and failed; aggregate fixture-2 was interrupted. Do not resume it without authorization. No prompts or expectations were adjusted to accept model results.
- Completed live-case measurements: legacy fixture-1 1,098,880 tokens / 35 turns / 1,354.9s; legacy fixture-2 1,316,523 tokens / 43 turns / 993.9s; aggregate fixture-1 3,562,999 tokens / 74 turns / 1,516.1s. These totals reflect the rejected per-source expansion, not the restored four-request contract.
- Outstanding saved-run findings include malformed legacy submissions, a health transcript reader decoding rejected JavaScript before checking failure, an assertion requiring every submission attempt to succeed despite recovery, and fixture metric/support-code expectation mismatches. The expansion correction does not claim to fix these separate issues.

## Completed

- Released guard-only 1.7.25 from main as `0154f407`; normal hooks and release CI passed. The user updated the app. Its installed pipeline rejects a shortened audit directory without creating files and accepts the correct retry. Offline evidence: `.solid-coder/.artifacts/test/installed-guard/20261105T121442Z`.
- Restored same-session aggregate validation recovery through the existing continuation interface, a shared recovery provider and a native decorator. Retained deferred transport/script recovery. Extracted the continuation-test responsibilities requested by review. Hook/client-policy checks: 640 tests and 10 subtests passed.
- Fixed nested and flat instruction deduplication to compare bound prompts and output contracts as well as workflow/step IDs. Added explicit nested assignment coordinates and retained flat persisted IDs. Existing matching/grouping/rendering roles are injected; group construction uses its requested narrow factory. Loaded-workflow regression covers both formats and exact instruction/address association. Focused checks: 45 tests and 12 subtests passed; full offline flow-engine harness: 844 tests and 47 subtests passed.
- Earlier legacy follow-up assertion correction remains in the working tree: allow legacy fix guidance and fix submission after findings; retain unrelated-tool rejection.

## Rejected implementation: whole-fixture review coverage (historical)

- Extended the existing expectation dataclass and unchanged loader with relative source mappings, per-source rule requirements and fixture-wide coverage. Existing primary decisions, unit names and metric checks are unchanged. The owning fixture expectation files declare the additional sources; no scenario manifest or new live suite was added.
- Split preparation into project, profile and artifact capabilities using the existing preparation interface. Load the selected profile once. Each additional source becomes the unwritten target in a fresh copy of the full project, preserving its relative path and complete supporting context. Reject absolute or escaping target paths.
- Kept the original request execution/finally capture in `LiveGateRequestExecution`; `LiveGateExecution` now coordinates the declared components and aggregates expected review failures. Injected the process boundary so offline tests can intercept hook execution without intercepting Git project setup. Existing artifact registration and session measurement collection remain in use.
- Separated workflow/legacy findings verification and evidence projection behind narrow contracts, retaining the existing facade methods. Per-file applicability no longer falsely requires ISP on a class-only file; fixture-wide coverage still requires all seven families, with ISP exercised on protocol-containing sources.
- The offline boundary regression covers both fixture folders and both modes, including injected verification failure: 68 requests across eight subcases. It checks exact buffers, relative paths, exactly-once review, complete context snapshots, absent prospective targets, timing/artifact preservation, and continuation after a verification failure.
- Saved-evidence replay caught a new typed-field mistake in the added legacy unit check (`ReviewUnit.name`, not its wire alias `unit_name`). Added failing regressions before fixing it.
- Replay also exposed an older verifier defect: the unscored MCP submission normalizer intentionally strips persisted violations. Added a failing scored-result regression and reused the production `TypedLegacyViolationExtractor` for severity verification. Keep the MCP batch parser for identity/coverage checks. Production scoring and classification prompts were not changed.

## Validation before the live run (historical)

- Normal `mise run test`: **3,469 passed, 391 subtests passed, four skipped**. One existing pytest assertion-rewrite warning remains non-fatal.
- Ruff lint, formatting and whitespace checks pass across all 98 changed Python files.
- Copied-package smoke passed: both clients' four MCP servers, all ten hook startups and invalid-config write denial. Development support remains outside the package allowlist.
- Replayed both saved legacy cases successfully. The saved class-only aggregate review passes its six applicable per-file families, but still fails fixture-wide coverage for missing ISP. Adding the saved protocol-containing review satisfies all seven families. Replay used no model calls.
- Collection-only `pytest --collect-only --live --model codex -q` selects exactly four default cases: legacy/workflow, each with fixture-1/fixture-2.
- Reviewer remains enabled. No classification prompt/scoring edits, live runs, staging or commits were performed during this continuation. Temporary patch generators were removed.

## Next

The single-request correction is complete locally and offline validation passed. Investigate the separate saved-run failures with the user before making further changes or requesting another live comparison. The unrelated SPEC-076 fixture-parity/project-context draft remains unchanged and is not claimed complete here.

## Review conventions encountered

Review required protocol descriptions to state their contract, `unit-test` for test helpers, and a `service` category on a construction coordinator. Two reviews disagreed over Python frontmatter placement. The accepted renderer now has a single solid metadata block immediately above its class, with no competing summary docstring. Do not bypass review or duplicate metadata to game it.
