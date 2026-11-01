# Live test suite organization handover

## Current consolidation checkpoint — 2026-10-28

This checkpoint supersedes the historical architecture descriptions below. The user approved one shared live review runner, explicit model/mode/workflow/fixture/expectation arguments, aggregate-only flow-engine review debugging, no per-rule/per-model live suites and no rule scenario manifests. Point 5 and the explicitly authorized shared-runner consolidation are complete. Stop here. No live test execution, prompt/scoring changes, or point 6 execution are authorized.

- The other task completed Git fixture isolation in commit 47648ab3. Keep its branch and changes intact.
- SolidGateOnWriteE2ELiveBase now delegates preparation, execution and verification under tests/workflows/review/support/gate/. It reuses LiveWorkflowE2ELiveBase and the existing aggregate wrapper.
- LiveReviewCaseFactory validates invocation arguments and fixture-owned expectations before execution. LiveCaseCatalog selects four default gate cases and 53 workflow/fixture debug mappings, all through the same live review class. Model profiles are explicit and backend-neutral.
- CLI supports --mode legacy/workflow, --workflow one or comma-separated IDs, --fixture and repeated --expectation. Workflow debugging requires a fixture; aggregate is the only live flow-engine mode.
- Fifty fixture-owned expectation files carry 53 workflow mappings. Root findings/metric content was preserved. JSON/YAML is expected result data, not invocation scenarios. The user asked why fixture JSON remains; this distinction was explained.
- Removed the seven old rule assertion/execution bases, the LSP relationship live class, TEST-2 helper, dead DRY expectation model, eleven rule live-cases manifests, gate manifest and obsolete broad legacy sweep manifest. Removed duplicate TEST-4/5/6 expectation tables after copying their assertions into fixture-owned mappings.
- Shared checks preserve records, counts, severity, metric evidence, empty-array fallback, location uniqueness, source grounding, ordering and inspection identity correspondence. Missing required projected fields now fail even when another record has the field.
- run_case now invokes unittest.TestSuite so class setup/cleanup runs. Protocol audit regressions target the extracted verifier instead of the old monolith method.
- Remaining live-cases manifests belong to distinct opt-in protocol/benchmark boundaries; their invocation behavior has not been consolidated into rule reviews. The old local-server boundary and legacy IntegrationTestBase remain pending a separate coverage decision, rather than deleting a distinct server lifecycle.
- Verification: full offline suite **3333 passed, 4 skipped, 373 subtests passed in 164.15s**. This ran with access to the local Swift analysis tools. The restricted run had LSP semantic-analysis failures; all 11 focused LSP checks passed with the tool access.
- Focused protocol/selection checks: **56 passed**. The 12 offline Codex protocol regressions now target the extracted verifier, grouped under tests/harness/tests/codex_protocol/ with transcript support under testSupport/harness/codex_protocol/. Missing ledger files correctly fail protocol assertions; failed workflows fail before attempting to read missing scored results.
- Package regression: **5 passed**. The previously recorded marketplace publishing-boundary issue remains unresolved; this refactor does not fix publishing.
- Collection only: Codex and Claude profiles each select exactly four default gate cases; srp/fixture-1 and unit-testing-test-2/fixture-3 each select exactly one debug case. No models were started by these checks. git diff --check passes.
- No live model tests were run. Mandatory write reviews remained enabled. No ordinary test process remains running.

## Historical resume instruction

### Latest authorization — 2026-10-28

The user resumed the live-test consolidation. Reuse `SolidGateOnWriteE2ELiveBase`; do not add legacy/flow-engine subclasses. The same shared runner must accept model, mode, workflow(s), fixture source and expectation path as arguments for the default gate tests and CLI debugging. Flow-engine live reviews are aggregate-only. Do not introduce scenario JSON files or `live-test-cases/`; JSON/YAML is for fixture-owned expected results. Preserve rule-specific assertions as reusable checks and expectation data before deleting the redundant classes. Separate startup/stop-hook/patch protocol tests and offline tests remain separate boundaries. No live model runs or prompt/scoring changes are authorized.

The first proposed helper patch was blocked by the write review (missing frontmatter, multiple types in a module, static loading logic); it was not written. `tests/AGENTS.md` was updated to the agreed conventions. Work resumed after the app restart; keep the write review enabled and address its findings. Consolidation is still in progress; do not claim that the old 40-case catalog has already been replaced.

The user approved the six-point plan below and explicitly instructed: **stop after every point**. Complete only one point per authorization, report its result, and wait for the user before advancing. Read this file after compaction. Do not resume the stopped full live sweep.

Historical checkpoint: **5 — in progress (2026-10-27)**; see the completed 2026-10-28 checkpoint above. The user authorized fixing harness defects with existing parsers and typed models, focused regression tests, no prompt/scoring changes and no live runs. Stop after point 5; point 6 is not authorized. The point 4 marketplace packaging finding remains open. Every live case retains token/turn/time reporting, including failures and unavailable capture states.

## Agreed plan

1. Categorize the existing tests: default gate, rule debugging, protocol debugging, or benchmark.
2. Make selection explicit before live suites are collected. Select the requested model profile explicitly; do not accidentally run other backends.
3. Consolidate repetitive live test bodies into the existing shared scenario runner, with workflow/invocation/fixture/expectation data describing each case. The default gate contract uses the real hook, parameterized by legacy/workflow mode and fixture. Do not create separate per-rule or per-model suite hierarchies.
4. Move tests and support into their owning locations, updating imports and references without changing prompts, scoring, or expectations. Remove redundant test bodies after mapping their unique assertions to shared expectation data; preserve genuinely distinct coverage.
5. Address harness defects needed to trust the primary suite: Git initialization, typed results, complete capture on failure, and valid JavaScript submission handling.
6. Show the collected default/debug selections and any new fixtures before running live tests.

## Intent and boundaries

- The normal live/e2e entry point should exercise the actual health-check/write gate through legacy and aggregate flow-engine routes. The proposed initial set is compliant/violating fixtures for each route: four gate executions, subject to fixture review in points 3 and 6.
- Fast unit tests retain their normal role. Individual rules, lifecycle/protocol scenarios, broad legacy sweeps, and benchmarks are explicit debugging tools.
- Debugging sequence: full aggregate gate mismatch → selected rule and same fixture in aggregate mode → granular rule workflow → confirmed fix → focused rerun → full gate verification.
- Reuse the existing generic workflow runner and model-profile infrastructure. The same fixture, expectations, and workflow should work against explicitly selected profiles. No hardcoded Codex-only execution framework.
- Test execution/assertion code belongs in tests/. Fixtures, mocks, expectations, and test-only YAML belong in root testSupport/, following responsibility ownership and neutral fixture-n naming.
- Canonical production rule YAML remains in workflows/ because the gate depends on it. Test-only wrappers and benchmark experiments must not become shipped workflow dependencies.
- scripts/release-smoke.py has a verified copied-package allowlist that omits tests/ and testSupport/. The root marketplace source still points to the repository root and does not establish the same distribution boundary; see the point 4 finding below.
- No prompts, scoring, or expectations change as part of organization. Moving a failure into an opt-in category is not a fix.
- No live tests should run during points 1–5 without a new explicit user instruction. Point 6 presents selections/fixtures before live execution.

## User clarification after point 1 — consolidation is required

The user clarified that categorization alone is insufficient: repetitive live tests should become cases for one shared runner rather than multiple rule/model suites. Categories are case-selection metadata, not separate execution implementations.

- Case differences are the actual invocation/entry point, fixture/context, workflow or workflows, parameters, execution/presentation policy, and expectation mappings.
- Select the model profile at invocation time; reuse the same case against different profiles instead of duplicating Codex/Claude test classes.
- Reuse LiveWorkflowScenario, LiveWorkflowE2ELiveBase, and LiveRuleValidationExpectation rather than introducing a competing harness.
- Existing LiveWorkflowE2ELiveBase._wrap_scenario already wraps one arbitrary workflow using execution_mode and presentation_mode in a temporary project's .solid-coder/workflows/live-workflow-wrapper/workflow.yaml.
- The current generic test wrapper accepts one workflow_id. Multiple included workflows are supported by the engine (the production aggregate review already includes a collection of rules); verify/reuse that include/group mechanism when extending the same test wrapper to a selected workflow list. Do not claim the current test wrapper already accepts a list.
- Keep test-only generated wrapper YAML out of the distributed workflows/ tree.
- Preserve the real hook invocation for gate cases; a direct flow_start is not a substitute for testing the write gate. Different entry points use shared execution/evidence/expectation infrastructure with their existing boundary invocations.
- Shared execution logic does not imply automatically running every fixture/mode/model combination. Default selection remains the small gate set; rule/debug/benchmark cases require explicit selection.
- Point 1 markers are preliminary inventory labels. They do not satisfy consolidation and do not authorize starting point 2. The stop-after-each-point requirement remains active.

## Point 1 approach

Use standard pytest module markers: live plus exactly one of live_gate, live_rule_debug, live_protocol_debug, live_benchmark. Register descriptions in pytest.ini. Do not add selection hooks, move tests, create a new test runner, or change execution behavior in point 1.

Categorize real live tests only. Names containing live/e2e are insufficient: test_live_workflow_wrapping.py, test_live_rule_contracts.py, test_health_check_e2e.py, and test_dry_live_scenarios.py are non-live wiring/mocked tests and remain unmarked.

The legacy full-review/SRP comparisons and SRP single-prompt experiment are benchmark support, rather than default gate coverage. Existing broad legacy apply/health sweeps are rule debugging; a separate review-debug directory is not required.

## Stopped sweep and known failures

The user stopped the Codex-only sweep. All tracked coordinator/child processes were confirmed gone. Do not restart it automatically.

- Report: .solid-coder/.artifacts/test/codex/e2e/full-suite-20261027T150800Z/progress.json
- Audit: same directory, tool-audit.json
- Exact selected nodes: .solid-coder/.artifacts/test/codex/e2e/full-suite-codex-nodeids.txt
- Top-level results: 11 passed, 5 failed, 1 interrupted, 49 unrun; 66 selected. Runtime about 35m32s.
- The real Codex stop hook blocked an early stop and the flow then completed.
- Captured sessions showed 10 failed/rejected flow submission attempts. Passing eventual completion does not satisfy a zero-retry assertion.
- Legacy sweeps lack LSP fixture-3 and code-smells fixture-2 expectations.
- HealthFlowInvoker treats typed HealthViolation objects as dictionaries.
- The transcript reader supports literal arguments but fails on legitimate JavaScript variable/helper-built submissions. Do not constrain model syntax or execute untrusted transcript JavaScript to hide this gap.
- The full legacy smoke produced no submission output files and failed before preserving a complete runtime capture.
- The flat submission write-gate fixture was not initialized as a Git repository.
- The old apply smoke tolerates classification mismatches; DRY fixtures 1/3 and SRP fixture 2 mismatched.

## Next boundary

Historical checkpoint after point 3: points 1–3 were complete. Point 4 was subsequently authorized and is now complete. Do not resume the stopped sweep.

## Point 4 result and verification

Completed the authorized organization work. **Stop after this point; no live runs or point 5 work are authorized.**

- The shared entry is `tests/integration-tests/test_live_cases.py`. Distinct gate, stop-hook, MCP startup, metric, catalog, source-relationship and benchmark test bodies are grouped under their owning integration boundaries. Backend-specific local-server lifecycle coverage is under `tests/integration-tests/models/local/`.
- Review assertion/execution support is under `tests/workflows/review/support/`. Deterministic rule tests remain under `tests/workflows/review/rules/<rule>/`. Generic harness execution and its unit tests remain under `tests/harness/` and `tests/harness/tests/`.
- Stop-handler unit tests now live under `tests/mcp-server/hooks/stop/`; their shared doubles are under `testSupport/mcp-server/hooks/stop/mocks/`. Hook CLI schema tests are grouped under `tests/integration-tests/hooks/schema-validation/` with distinct pre-tool/post-tool filenames, resolving the previous collection collision without removing coverage.
- Rule fixtures, expectations and manifests now have one location under `testSupport/flow-engine/rules/<rule>/`, including the previously co-located unit-testing fixtures 1–16. Existing fixtures 17–31 remain there. Multi-file fixture folders and neutral names are preserved.
- Runtime mocks/fixtures are under `testSupport/mcp-server/`; shared review source projects are under `testSupport/shared/review-comparison/`. Harness fixture factories and model profiles are under `testSupport/harness/`. Identical remote profile copies were removed; the distinct legacy local-server profile is retained under `testSupport/harness/integration-tests/models/local.toml`.
- Private benchmark YAML/resources moved from public `workflows/review/experiments/` to `testSupport/integration-tests/mcp/review-benchmarks/workflows/`. Tests stage them in isolated project workflow catalogs, using the same workflow IDs and bytes. The single-prompt SRP benchmark stages its selected fixture as the source under review.
- Updated imports, manifest contract/fixture paths, root-depth calculations, the shared entry selector, profile loading, standalone CLI rule-asset resolution, and test documentation. Removed obsolete empty/cache directories. Historical specs and reports retain their original paths as historical records.
- Integrity verification: all **32 public workflow files** and **122 moved assets** match the hashes recorded before the moves (removed identical model-profile copies resolve to their canonical equivalents). No prompt, classification schema, scoring or fixture expectation content changed. Existing unrelated production edits remain intact.

Verification completed without live models:

- Full non-live suite: **3302 passed, 4 skipped, 370 subtests passed** in 163.75s. Local SourceKit/mise subprocess checks require execution outside the sandbox; the focused 17 checks passed there too.
- After the final stop-handler move: **45 focused checks passed**. Standalone unittest discovery for the two fixture-factory consumers: **31 passed**.
- Package regression: the copied package excludes tests, testSupport, development handovers and experimental workflows; its public entry workflows load with their nested fragments through the owning rule declarations.
- Actual copied-package smoke passed all **8 MCP entries** across Claude/Codex manifests, all hook startups, and deterministic invalid-config write-gate denial. This used the existing `.venv` Python with the smoke script's cleaned child environment; no fresh dependency provisioning or model execution occurred.
- Collection-only checks retain four default gate cases for Codex and Claude (`opus` profile), 15 Codex protocol cases and 5 Codex benchmarks. Case selection does not execute those live cases. `git diff --check` passes.

### Open packaging finding

`scripts/release-smoke.py` proves the allowlisted copied-package boundary. It does **not** control the marketplace's source. `.agents/plugins/marketplace.json` still declares local source `path: "."`. The existing Codex 1.7.22 installed cache contains `tests/`, `.claude/docs/` and the old experimental workflows; it predates the new root testSupport layout. Therefore do not claim the marketplace route excludes development content or that the new testSupport tree is excluded by that route. No installed plugin, publishing configuration, or marketplace source was changed. A clean publication source/artifact remains a separate decision; ignore rules do not solve that boundary.

Point 4 is complete as an organization and packaging-check step, with this finding explicitly unresolved. Point 5 harness defects and point 6/live execution remain pending user authorization.

## Point 3 result and verification

### Shared cases and execution

- tests/integration-tests/test_live_cases.py is the single pytest entry. LiveCaseCatalog reads live-cases.json manifests under testSupport/. Manifest defaults share the contract, invocation and expectation data; cases supply only differences. LiveCaseDefinition.create_case binds the selected profile, fixture, setup fixture, configuration and method arguments. The existing execution/evidence runners still perform the actual work.
- Removed repeated Codex/Claude/Haiku/Opus/Sonnet wrapper suites and constant-only rule base classes. Canonical rule cases live under testSupport/flow-engine/rules/<rule>/live-cases.json; metric expectations are parsed through the existing LiveRuleValidationExpectation. Parallel expected-value arrays and their fallback builder were removed.
- Specialized assertion helpers remain where they verify distinct behavior: DRY repository candidates, ISP extension preparation, LSP relationship/inspection ordering, SwiftUI facts, and unit-testing classifications. Unique Codex startup, apply-patch, stop-hook and comparison implementations remain explicit opt-in boundary checks rather than being reduced to metric counts.
- The TEST-1 fixture methods are case arguments for one shared classification/evidence assertion. Fixture-1 isolation checks were merged into its full-unit-testing run so overlapping assertions do not launch another model. TEST-2 has three shared fixture cases, with aggregate/granular selected at invocation time; both Codex and Claude profiles use the same contract now.
- Preserved all three frontmatter fixture expectation maps. ISP extension-first metadata distinguishes the reviewed extension from the protocol file required during initial setup.
- Shared backend configuration now lives in LiveTestBase. Protocol bases reuse it instead of requiring provider-only subclasses. Named model profiles remain selected explicitly; no live model is selected implicitly.
- Reused the existing temporary workflow wrapper. It accepts one workflow or an explicit included_workflows tuple and uses the engine's existing include mechanism. Both modes were checked locally with the real workflow loader. No multi-workflow CLI selector was added.
- When a rule's execution policy is explicitly selected, the wrapper uses canonical solid-file-review so an inner aggregate-only bundle does not override granular debugging. Direct TEST-2 inclusion keeps its own workflow. The ISP aggregate-only custom YAML wrapper was removed in favor of this shared mechanism.
- Legacy broad apply/health sweeps are two opt-in cases: --live --model PROFILE --workflow legacy-principles. Their historical tolerance of classification mismatches remains unchanged; consolidating them did not fix that harness defect. Local server lifecycle coverage remains backend-specific and is not part of the default gate.

### Default gate matrix

Canonical data: testSupport/integration-tests/hooks/write-gate/live-cases.json. Every default case invokes the actual mcp-server/hooks/pre_write_gate.py through the same SolidGateOnWriteE2ELiveBase contract:

| Case ID | Feature flag | Source | Expected permission |
|---|---|---|---|
| gate:legacy:fixture-1 | legacy | Existing locked violating comparison fixture | deny |
| gate:legacy:fixture-2 | legacy | New GreetingProviding/GreetingProvider fixture | allow |
| gate:workflow:fixture-1 | workflow | Same locked violating fixture | deny |
| gate:workflow:fixture-2 | workflow | Same new fixture | allow |

- The workflow route uses the production aggregate gate. The contract requires completed engine events and a combined model submission, persists typed results, and retains the original violating-fixture metric/provenance assertions. The compliant route requires persisted COMPLIANT results; an empty allow response alone is insufficient.
- The legacy route requires persisted findings for all seven active principles and the expected severity/permission outcome, with no engine run. This checks that the feature flag actually activates legacy review.
- Both routes assert the selected backend/model, reviewed-buffer hash, prospective destination remaining absent, and isolated audit storage. Gate projects use the existing GitWorkingTreeFixture; the flat-envelope opt-in case reuses this provisioning too.
- Codex captures reuse the existing authentication/runtime-preservation methods and survive hook failures. Protocol audits reject foreign review tools, require terminal review evidence, and reject subsequent tool calls. The dedicated early-stop hook case remains opt-in and was retained. Claude does not yet have equivalent raw tool-transcript auditing; full capture deficiencies remain point 5.
- The new neutral fixture is testSupport/integration-tests/hooks/write-gate/fixtures/fixture-2.swift. Its live classification is NOT validated. No expectation or prompt was changed in response to model findings because no live models were run.
- Per-case token/turn/time console output and JSON reports from point 2 remain active for every selected case. Existing capture gaps still report unavailable rather than zero.

### Verification and remaining boundary

- Local suite: **203 passed, 18 subtests passed**, covering harness readers, case bindings, wrappers, deterministic gate flow, DRY wiring and Codex protocol evidence. Following the last benchmark eligibility correction, **57 focused checks passed**, including the new preservation check for the existing Claude SRP benchmark. These use inert contracts, mocks or saved transcripts; no live test model calls occurred.
- Collection-only checks: default gate = 4 for Codex and 4 for Claude; SRP fixture-1 = 1 in either execution mode; TEST-2 = 3 shared fixtures for either backend; Codex protocol = 15; Codex benchmarks = 5; Claude benchmarks = 1; legacy-principles = 2.
- Catalog totals per selected backend: rule debugging = 40 Codex / 40 Claude, protocol debugging = 15 Codex / 12 Claude, benchmarks = 5 Codex / 1 Claude. These are opt-in catalogs, not an instruction to run them all.
- Full ordinary collection reaches 3291 cases but still has the known duplicate test_validate_json_schema.py module-name collision between tests/mcp-server/hooks/ and tests/scripts/. Full log: .solid-coder/.artifacts/test/live-suite-organization/point-3-collection.log. It was not worked around or fixed in this point.
- git diff --check passed. Public workflow prompts, IDs, schemas, scoring and existing fixture expectation values were not changed in point 3. Earlier unrelated work remains in the working tree.
- This is Python test-harness work; Xcode build/lint/UI commands were not applicable. Validation used pytest and the existing engine loader.
- The point 4 moves and packaging check are complete; details follow below. Reader/capture defects and broader harness correctness remain point 5. Present selected fixtures and cases before live runs in point 6. No real model classifications or gate outcomes should be described as passing yet.

Historical point 3 stop: point 4 was later authorized. The current stop is after point 4; do not begin point 5 or launch a live test.

### Follow-up: authorized dead-test-code cleanup

The user subsequently requested deleting dead code in tests. Removed 12 unused imports, four unused project-root constants, the unread ALLOW_AUXILIARY_STEPS and EXPECTED_RULE_RESULT_COUNT attributes and their redundant case configuration entries, the unconfigured empty_state parameter/branch, and the obsolete direct unittest.main() entry point in the co-located helper. The existing typed expectation fields remain authoritative. Checked Python consumers and JSON case manifests before removing anything; active rule and protocol helpers remain intact.

Validation: 204 local tests and 18 subtests passed; the four default gate cases still collect; git diff --check passed. No live tests, production changes, prompt changes or expectation changes. This narrow cleanup did not begin or authorize the broader point 4 reorganization.

## Point 2 result and verification

- Added one parameterized entry, now tests/integration-tests/test_live_cases.py. Its catalog reuses existing contract definitions and its execution adapter invokes their existing runners; no new per-rule or per-model suite classes were added. Consolidation and relocation were completed in points 3–4.
- Live selection happens before pytest collects live cases. Ordinary pytest ignores marked live modules; directly naming an old live module requires the shared CLI. Missing/unknown model profiles and unmatched case selections fail with a usage error rather than falling back to another suite.
- --model selects an explicit named testSupport/harness/models profile. Existing helpers receive that profile through a scoped loader override and the existing child-process environment scope. Backend-specific protocol implementations are still respected. Normal profile loading outside a case is unchanged.
- --workflow, --execution, --fixture and --case select existing configured debug cases. Execution overrides reuse the existing workflow wrapper. Fixture selection filters configured contracts; it never substitutes source into unrelated expectations. Most rule fixture matrices still live inside old test methods and will become explicit data in point 3.
- --protocol and --benchmarks are explicit selections. The TEST-2 function contract declares its workflow/fixture/mode/backend metadata; it remains Codex-only until its existing execution code is consolidated. Unsupported combinations fail rather than pretending another backend was run.
- Every shared live case now prints model, tokens, model turns, elapsed seconds, status and a JSON report path. Reports live under .solid-coder/.artifacts/test/live-cases/<run>/case-metrics.json. Both passed and failed reporting are covered by inert contracts.
- Measurements reuse existing typed Codex token readers and registered session artifact directories. Copied transcripts are deduplicated. Codex turns count distinct cumulative usage updates; Claude turns use CLI num_turns. The JSON records these sources and the timing scope. Missing capture is explicitly unavailable, not zero. Known old capture defects remain point 5; the report does not claim complete usage where captures are missing. No actual live usage was validated in this point.
- The inert Python source fixtures originally stored as .txt were renamed to .py under testSupport/harness/live-selection/fixture-1/. They simulate collection/profile selection without launching models.
- Validation: tests/harness/tests passed **155 tests and 18 subtests**. This includes saved Codex/Claude usage, transcript-copy deduplication, failed-case reporting, scoped profile restoration, explicit profile/model binding, missing-profile rejection, and prevention of unwanted live imports.
- Collection only: Codex default gate = 1; SRP aggregate/Codex fixture-1 = 1; SRP granular/Claude fixture-1 = 1; TEST-2 aggregate/Codex = 3; Codex benchmarks = 5. No model calls were made by these checks.
- Full ordinary collection reached 3269 cases but failed on duplicate module name test_validate_json_schema.py in tests/mcp-server/hooks/ and tests/scripts/. This remains an organization/import issue; no test files were renamed or import-mode policy changed in point 2.
- git diff --check passed. No public workflow prompts, scoring or expectations were changed in point 2.

Implemented commands (examples, not permission to run them):

```bash
pytest --live --model codex
pytest --live --model claude --workflow srp --execution aggregate --fixture fixture-1
pytest --live --model codex --workflow srp --execution granular --fixture fixture-1
pytest --live --model codex --protocol
pytest --benchmarks --model codex
```

At the end of point 2, the default was only the existing aggregate denial gate contract. Point 3 implemented the four-case matrix described above; it has only been checked locally and by collection, not with live models.

## Point 1 result and verification

- Added module-level standard pytest markers to 34 existing live test modules. Every live case has live and exactly one category marker.
- Added pytest.ini marker descriptions only. No addopts, selection hooks, backend selection, test moves, prompt edits, scoring edits, expectation edits, or production changes.
- All 125 genuine live cases collected successfully and passed category checks. The 66 Codex cases match the stopped sweep inventory.
- Collected the four misleadingly named non-live modules separately: all 18 fast wiring/mocked cases remain without live markers.
- Python AST parsing succeeded for every changed test module; git diff --check passed.
- No tests were executed and no live model/API calls were made.
- Generated collection evidence: .solid-coder/.artifacts/test/live-suite-organization/point-1-classification.json.

| Category marker | Modules | All profiles: cases | Codex cases |
|---|---:|---:|---:|
| live_gate | 1 | 2 | 1 |
| live_rule_debug | 20 | 90 | 45 |
| live_protocol_debug | 9 | 27 | 15 |
| live_benchmark | 4 | 6 | 5 |
| Total | 34 | 125 | 66 |

The existing live_gate category currently contains only the workflow aggregate denial contract, with Codex and Claude variants. The agreed legacy/workflow × compliant/violating default set is still work for point 3. These counts describe existing cases, not the intended final default set.

## Historical point 1 module inventory (before consolidation and moves)

| Current module | Category |
|---|---|
| `tests/harness/integration_tests/test_codex.py` | Rule debugging |
| `tests/harness/integration_tests/test_haiku.py` | Rule debugging |
| `tests/harness/integration_tests/test_llm.py` | Rule debugging |
| `tests/harness/integration_tests/test_opus.py` | Rule debugging |
| `tests/harness/integration_tests/test_sonnet.py` | Rule debugging |
| `tests/harness/test_apply_patch_gate_e2e_live.py` | Protocol debugging |
| `tests/harness/test_codex_mcp_startup_live.py` | Protocol debugging |
| `tests/harness/test_legacy_health_comparison_live.py` | Benchmark |
| `tests/mcp-server/harness/test_co_located_metric_e2e_live.py` | Protocol debugging |
| `tests/mcp-server/harness/test_component_metric_e2e_live.py` | Protocol debugging |
| `tests/mcp-server/harness/test_flat_submission_gate_live.py` | Protocol debugging |
| `tests/mcp-server/harness/test_flow_e2e_live.py` | Protocol debugging |
| `tests/mcp-server/harness/test_flow_session_scoping_live.py` | Protocol debugging |
| `tests/mcp-server/harness/test_flow_transition_gate_e2e_live.py` | Protocol debugging |
| `tests/mcp-server/harness/test_rule_prompt_review_comparison_live.py` | Benchmark |
| `tests/mcp-server/harness/test_solid_gate_on_write_live.py` | Default gate |
| `tests/mcp-server/harness/test_solid_review_comparison_live.py` | Benchmark |
| `tests/mcp-server/harness/test_workflow_catalog_e2e_live.py` | Protocol debugging |
| `tests/workflows/review/rules/code-smells/test_code_smells_validation_live.py` | Rule debugging |
| `tests/workflows/review/rules/dry/test_dry_validation_live.py` | Rule debugging |
| `tests/workflows/review/rules/frontmatter/test_frontmatter_validation_live.py` | Rule debugging |
| `tests/workflows/review/rules/isp/test_isp_validation_live.py` | Rule debugging |
| `tests/workflows/review/rules/lsp/test_lsp_repository_relationship_live.py` | Rule debugging |
| `tests/workflows/review/rules/lsp/test_lsp_type_inspection_live.py` | Rule debugging |
| `tests/workflows/review/rules/lsp/test_lsp_validation_live.py` | Rule debugging |
| `tests/workflows/review/rules/ocp/test_ocp_validation_live.py` | Rule debugging |
| `tests/workflows/review/rules/srp/test_aggregate_srp_validation_live.py` | Rule debugging |
| `tests/workflows/review/rules/srp/test_srp_single_prompt_validation_live.py` | Benchmark |
| `tests/workflows/review/rules/srp/test_srp_validation_live.py` | Rule debugging |
| `tests/workflows/review/rules/structured-concurrency/test_structured_concurrency_validation_live.py` | Rule debugging |
| `tests/workflows/review/rules/swiftui/test_swiftui_validation_live.py` | Rule debugging |
| `tests/workflows/review/rules/ui-testing/test_ui_testing_validation_live.py` | Rule debugging |
| `tests/workflows/review/rules/unit-testing/test_test2_modes_live.py` | Rule debugging |
| `tests/workflows/review/rules/unit-testing/test_unit_testing_validation_live.py` | Rule debugging |
