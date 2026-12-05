# SPEC-076 execution plan: fixture parity and complete review coverage

## Status — 2026-10-30

Design only. Follow the [spec](../SPEC-076.spec), including its inspected reuse audit and existing interface/dependency map. No fixture, harness, prompt, scoring or production changes are implemented by this plan. Live execution requires explicit authorization.

## Implementation boundaries

- Reuse SolidGateOnWriteE2ELiveBase, LiveReviewCaseFactory and the existing preparation/execution/verification collaborators. No new executable class, model-specific suite or rule-specific suite is currently proposed.
- Reuse ReviewComparisonSourceProject, GitWorkingTreeFixture, existing expectation models/loaders, typed evidence readers and LiveCaseMeasurements. Extend these owners rather than building another runner, fixture loader, transcript reader or measurement framework.
- Production ApplyPatchReviewer/PatchHandlerPlanner already provide multi-file patch routing. Leave production routing unchanged; this work exercises the existing real hook with one prospective subject per request.
- Production semantic-first repository fallback remains in [SPEC-075](../../SPEC-064-source-symbol-provenance/bugs/SPEC-075-semantic-workspace-context/SPEC-075.spec). Valid fixture project setup must not conceal that production gap.

## Ordered execution and review gates

1. **Review paired source and expectation inventory.** Present the capability map, every health-check metric's source evidence, full proposed Swift sources, shared unchanged context files and every review subject. Preserve DRY-3 as an intentional legacy/workflow difference. Show both case inventories and expected per-group request counts before changes.
2. **Review minimal shared-harness wiring.** Show exact changes to the existing case context and fixture-owned expectation schema: deterministic project-relative subject paths, per-subject expectation references, applicable target checks and whole-case required metric coverage. Model/mode/workflow remain arguments; no invocation manifest. Retain existing LiveGatePreparing/LiveGateRunning interfaces. Trace the current fresh-audit assertion and capture paths so repeated requests cannot collide. No new abstraction without a demonstrated gap and review.
3. **Implement fixture parity and staging.** Use existing project creation, support copying, Git initialization and cleanup. Provide real isolated Swift module context, without making Package.swift a product requirement. For each subject, stage a fresh baseline project, remove only that subject from disk and send its exact source prospectively. Preserve all other case-specific components as baseline context while still selecting each for its own request.
4. **Extend existing execution and verification.** Iterate the agreed inventory through LiveGateExecution and the real hook. Capture each request independently; preserve failures and continue through the inventory. Reuse typed readers and shared assertions to check per-file outcomes, exact reviewed inventory, target applicability and required whole-case metric coverage. Keep expectations outside reviewed source scope.
5. **Extend measurement attribution using current capture.** Register every subject artifact directory with the existing measurement scope. Report per-file request/session counts, token usage including cache scope, turns and elapsed time, plus four logical project/mode totals. Sequential execution is the initial design; retain the distinction between group wall time and summed request time. Missing capture remains unavailable, not zero.
6. **Validate offline and present collection.** Type-check the agreed projects; verify source hashes and prospective-buffer staging. Use focused behavioral regression tests for omitted subjects, continuation after denial/failure, isolated captures and combined coverage/measurements. Reuse current test infrastructure; do not add static tests mirroring implementation or launch live models. Check that testSupport stays outside actual distribution contents. Show collected four default logical groups and every underlying subject request before seeking live authorization.
7. **Authorized live comparison only.** Use the selected explicit model profile for both legacy and aggregate workflow modes. Report decisions, classifications/reasoning/evidence, harness/provenance failures, tokens, turns, sessions and timing. Show mismatches before any prompt or expectation changes. A correct allow/deny outcome does not close coverage or transcript defects.

## Completion checklist

- [ ] Source parity, metric map, subject inventory and request counts reviewed.
- [ ] Exact expectation-schema and existing collaborator changes reviewed.
- [ ] Fixture staging and complete subject coverage implemented through the shared runner.
- [ ] Offline behavioral checks and packaging validation complete.
- [ ] Default collection and per-file/group measurement scope shown.
- [ ] Any separately authorized live results reported with unresolved failures preserved.
