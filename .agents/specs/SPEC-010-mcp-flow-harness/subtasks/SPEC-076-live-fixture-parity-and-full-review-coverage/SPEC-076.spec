---
number: SPEC-076
feature: live-fixture-parity-and-full-review-coverage
type: subtask
status: draft
parent: SPEC-010
blocked-by: []
blocking: []
---

# Equivalent live fixtures with full review-target coverage

## Description

Make the default legacy and aggregate flow-engine gate comparisons cover the same intended functionality and actually review every case-specific component. Reuse the shared live runner, explicit model profiles and fixture-owned expectations; keep valid Swift project setup separate from production provenance recovery. This spec covers test assets, staging, review selection and reporting, not a new review engine or classifier policy.

The current case-1 target has 100 lines and three review units; case-2 directly reviews only 21 lines and one unit. Case-2's extracted components are staged as support, so current allow/deny totals do not compare equivalent review scopes. No fixture, harness or production changes are implemented by this document.

## Input / Output

| Direction | Detail |
|---|---|
| Input | Neutral fixture-1 and fixture-2 project directories beneath testSupport/integration-tests/hooks/write-gate/fixtures/, their shared unchanged dependencies and owning expectations |
| Selection | Existing shared runner arguments for model profile, legacy/workflow mode and fixture; workflow mode remains aggregate |
| Output | An explicit reviewed-subject inventory, per-file gate/classification evidence and project-case totals with tokens, model turns, elapsed time and artifact references |
| Lifetime | Fixtures/expectations remain development assets; generated projects, build products and run evidence stay in configured ignored artifact or temporary directories |

## User Stories

As a maintainer, I want the existing gate runner to review paired catalog fixtures with equivalent capabilities and complete subject-file coverage, so I can compare legacy and aggregate behavior without mistaking unreviewed refactored components for verified compliant code.

Acceptance criteria:

- Each intended capability maps to concrete source locations in both cases before sources or expectations are changed.
- All case-specific components are actual review subjects, including extracted compliant services, contracts and composition code.
- Shared unchanged dependencies are explicitly identified as context; moving a component into support must not silently remove it from review.
- Both modes stage identical subject/dependency content for a selected fixture. File and unit counts may differ between designs and are reported.
- Every expected subject is reviewed even after another subject is denied; a case fails verification if any required subject is omitted.
- The compliant group requires all subject decisions to allow. The violating group uses per-file expectations and the corresponding combined deny outcome; not every file in that project must independently violate a rule.

## Technical Requirements

Follow the [execution plan](resources/ExecutionPlan.md) for ordered review and offline-validation checkpoints. The plan and interfaces below are drafts; no harness or fixture changes are implemented by this update.

### Inspected reuse and remaining work — 2026-10-30

| Action / search synonyms | Existing component | Reuse / adaptation |
|---|---|---|
| Stage: stage, prepare, provision | ReviewComparisonSourceProject.create, GitWorkingTreeFixture, LiveGatePreparation.prepare | Reuse isolated temporary projects, Git initialization, support copying and cleanup. Adapt staging for the agreed project/source inventory and real Swift module context. |
| Select: collect, enumerate, discover | LiveReviewCaseFactory, existing case definitions and fixture-owned expectations | Extend existing selection to read an explicit expected-subject inventory. FixtureDiscovery only pairs fixture paths with expectations; it does not establish which nested sources must be reviewed. |
| Execute: dispatch, iterate, review | SolidGateOnWriteE2ELiveBase, LiveGateCoordinator, LiveGateExecution.run | Reuse the real pre-write hook boundary and profile selection. Adapt the current single-Write execution to review every designated subject, preserving each request's evidence. No new runner or suite. |
| Production multi-file boundary: plan, dispatch, aggregate | ApplyPatchReviewer and PatchHandlerPlanner | Existing production patch routing already supports per-file handlers. Do not duplicate it or alter it for this harness task. Sequential single-subject Write requests remain the planned fixture validation boundary; do not silently switch to a multi-prospective-file patch. |
| Check: expectation, assert, verify | LiveReviewExpectationLoader, LiveReviewAssertions and existing typed result/event/transcript readers | Extend the owning expectation model/loader and shared assertions for exact subject coverage, per-subject results and case-level required metrics. No rule-specific assertions or scenario manifests. |
| Measure: usage, tokens, timing | LiveCaseMeasurements, record_artifact_directory and current typed usage readers | Reuse captured-session aggregation and deduplication. Add per-subject attribution and group totals; retain unavailable measurements on capture failure. No new transcript parser. |

No new executable class is currently proposed for SPEC-076. Extend the existing collaborators through their existing interfaces. New data consists of fixture sources/project configuration, expected subject coverage and per-subject outcome/artifact records. Review exact field/schema changes before implementation; this spec does not assume today's loader already accepts multi-subject expectations.

### Existing interfaces and dependency changes

```text
SolidGateOnWriteE2ELiveBase                         existing shared runner
  → LiveGateCoordinator                           existing coordinator
      preparation: LiveGatePreparing.prepare()    existing interface
        → LiveGatePreparation                     adapt staging/inventory
          → ReviewComparisonSourceProject.create()
          → LiveReviewExpectationLoader.load(path, workflow)
      execution: LiveGateRunning.run()            existing interface
        → LiveGateExecution                       adapt per-subject iteration/capture
          → real pre_write_gate.py                existing production entry point
          → existing capture and result-verification collaborators
      verification: existing injected verification interfaces
        → shared assertions + existing typed evidence readers
LiveCaseMeasurements                              existing group measurement scope
  ← record every subject artifact directory; reuse existing usage readers
```

Retain `prepare() -> None` and `run() -> None` on the existing injected collaborators. Their prepared case context gains the deterministic expected-subject inventory and per-subject source/expectation/artifact references; do not create model/rule-specific classes. Reuse existing LiveReviewExpectation for each subject. Extend its owning loader/model centrally for a group-level mapping of project-relative subject paths to owning expectation references plus required case-level coverage; mode/model/workflow remain runner arguments. This mapping is expected coverage, not a new invocation manifest. Show the exact schema before implementing it.

LiveGateExecution currently assumes one target and a fresh audit scope. When adapting it, keep each subject request/capture isolated so later requests do not trip that assertion or overwrite artifacts. Use a fresh staged project/audit context per subject, with identical baseline project hashes and only that subject supplied prospectively. Continue after a deny or captured per-subject failure; aggregate failures after attempting the complete inventory. Existing preparation/capture/cleanup code should own this lifecycle rather than new production review behavior.

Required new behavior is complete subject iteration, exact inventory verification, per-target applicability versus whole-case metric coverage, and per-subject attribution. Existing class names alone do not establish that behavior today.

### Paired capability and metric map

Before editing assets, show the user the map and proposed sources for:

| Capability | Required scope in both designs |
|---|---|
| Persistence | Save, read and remove roles remain represented |
| Reliability | Retry behavior and receipt recording remain represented |
| Price behavior | Signed-amount formatting and pricing choices remain represented |
| Labels | Normalization, presentation and export remain represented |
| Lifecycle | Refresh/reset intent is explicit; compliant behavior or narrower role design is agreed rather than deleting the capability to obtain an allow result |

The cases share intended capabilities, not identical correct runtime outcomes: the negative fixture intentionally violates design/contract rules. Resolve unspecified lifecycle behavior during fixture review, before writing sources.

Map every intended health-check metric to fixture evidence and expectations. Keep intentional legacy/workflow differences explicit, including the sunset DRY-3 workflow metric; do not restore retired scoring merely to make the two modes structurally identical. Do not adjust prompts, severities or expected classifications to accommodate a model response.

### Project and asset ownership

- Keep case-specific sources in each neutral fixture directory, clearly separated from shared unchanged dependencies. Stage shared sources consistently in both isolated projects.
- Describe each isolated test module with real Swift project context. A Package.swift is acceptable fixture configuration and does not become a production prerequisite.
- Offline preflight must establish that each intended project type-checks and that contextual declarations are visible. SourceKit queries must still receive the exact prospective target buffer without creating a placeholder target to make lookup succeed.
- Keep assertions/expectations outside reviewed source scope. Reuse existing fixture-owned JSON/YAML expectation loading rather than introduce scenario manifests duplicating runner arguments.
- Fixtures remain under testSupport and outside public distribution. Retain the authorized testSupport/**/fixtures/** write-review exclusion; support/harness implementation remains reviewed.

### Shared runner and complete subject selection

- Extend SolidGateOnWriteE2ELiveBase and its current preparation/execution/verification collaborators through case data and arguments. Do not introduce rule-specific or model-specific live suites.
- The current production gate normalizes one buffer. Context sources are not review targets; enumerate every designated subject and invoke the real hook for it through the existing runner.
- Preserve four default logical project/mode groups: fixture-1/fixture-2 in legacy/aggregate workflow mode. Each group can contain multiple per-file requests.
- For each request, stage the other project files as baseline context and provide the selected file prospectively. Preserve semantic snapshot safety; this spec does not require new production multi-buffer overlays.
- Collect all subject outcomes without stopping coverage at the first denial. Keep source selection deterministic and preserve failure artifacts.
- Report the final file inventory and expected request count before live execution. Complete refactored coverage can require more model sessions than the old single-file allow case; do not conceal that cost or promise equal token totals.

### Expectations and measurements

- Keep per-file expectations next to the owning fixture and assert the case's exact reviewed-file inventory.
- Verify applicable rules per target and required family/metric coverage across the whole case. Do not require ISP on every class regardless of applicability or silently omit required interface subjects.
- Reuse existing typed result/transcript/event readers. Preserve classification reasoning and source evidence, metrics, gate decisions, source hashes and complete captures.
- Report tokens with cached-input scope, model turns, session/request counts, per-file time and project-case totals. Keep collection, wall-clock and summed execution time distinctions explicit where requests run concurrently.
- Preserve current legacy completion/transcript-parser defects as separately identified failures until repaired under their owning scope. A correct allow/deny decision alone does not establish successful review coverage.

### Boundaries and review checkpoints

Production SourceKit-first repository fallback belongs to [SPEC-075](../SPEC-064-source-symbol-provenance/bugs/SPEC-075-semantic-workspace-context/SPEC-075.spec). This spec does not add Xcode/BSP discovery, enforce Package.swift on user projects, change scoring or replace the gate.

Review sequence before implementation/live work:

1. Review capability/metric parity, subject/dependency lists and proposed sources.
2. Review the exact shared-runner and expectation-schema changes; preserve current production input contracts.
3. Implement assets/staging/coverage and validate offline.
4. Show collected default selections and exact per-group gate-call/session scope.
5. Run live comparisons only after explicit authorization using the selected model profile; present mismatches before changing expectations or prompts.

## Connects To

| Boundary | Relationship |
|---|---|
| [SPEC-010](../../SPEC-010.spec) | Parent flow-engine review/gate integration |
| [SPEC-075](../SPEC-064-source-symbol-provenance/bugs/SPEC-075-semantic-workspace-context/SPEC-075.spec) | Independent production provenance fallback; source-only behavior is not hidden by fixture build setup |
| Shared live runner and explicit profile loader | Existing execution boundary for both modes and optional workflow debugging |
| Fixture-owned expectation loader and typed evidence readers | Existing source of assertions, capture and metrics |
| tests/AGENTS.md and root AGENTS.md | Standing ownership, layout and live-runner conventions |

## Diagrams

```mermaid
flowchart TD
    Select["Explicit profile, mode and fixture arguments"] --> Stage["Stage complete isolated fixture project"]
    Stage --> Inventory["Enumerate all case-specific review subjects"]
    Inventory --> Requests["Existing shared runner: real gate request per subject"]
    Requests --> PerFile["Per-file decision, applicable rules and evidence"]
    PerFile --> Continue["Continue until every subject has an outcome"]
    Continue --> Verify["Assert exact coverage and fixture-owned expectations"]
    Verify --> Report["Report per-file and whole-case usage, turns, time and failures"]
```

## Test Plan

### Offline — fixture contract and staging

- Both case inventories cover the agreed capability/metric map and compile in their declared project context.
- Every case-specific component is selected; shared unchanged dependency files remain context. Legacy and workflow inputs for the same case have matching source hashes.
- A selected buffer remains prospective during inspection while the other project files provide known context.
- Wrong or missing subject selection fails coverage rather than silently passing a subset.

### Offline — runner, expectations and evidence

- Multiple subject outcomes reuse the existing runner and typed readers, preserve all failures and continue coverage after a denial.
- Per-target applicability and whole-case family/metric coverage are asserted separately.
- Per-file and combined usage/turn/time capture is complete on success and failure; unavailable evidence is reported without inventing zero usage.
- Existing default/profile/workflow selection conventions remain intact; live tests do not run implicitly.

### Authorized live — default gate comparison

- Collect four logical fixture/mode groups with an explicit model profile, showing all underlying subject requests first.
- For each group, every designated subject has a gate outcome, complete evidence and its owning expectations evaluated.
- Report model mismatches, engine/harness errors, unresolved provenance and observed gate decisions distinctly. Preserve prompts and expectations until discrepancies are reviewed.

## Definition of Done

- [ ] Capability/metric map and final paired sources reviewed; required behavior is not absent from the compliant project.
- [ ] Every case-specific component is actually reviewed and exact coverage is asserted.
- [ ] Both isolated projects have validated Swift context; production Package.swift is not required by this work.
- [ ] The shared runner handles all subjects through arguments/case data, without new rule/model suites or duplicate scenario manifests.
- [ ] Expectations respect target applicability and required case-level coverage; known failures remain visible.
- [ ] Offline validation passes and default live selections/request counts are shown before execution.
- [ ] Any explicitly authorized live runs report full per-file/project results, usage, turns, sessions, timing and artifact locations.
