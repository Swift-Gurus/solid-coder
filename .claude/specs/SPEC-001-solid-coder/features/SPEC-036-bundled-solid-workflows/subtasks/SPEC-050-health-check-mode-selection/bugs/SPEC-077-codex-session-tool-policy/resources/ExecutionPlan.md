# SPEC-077 execution plan

Status: group 3a completed on 2026-10-31, followed by the four explicitly authorized default Codex live gate cases. Stopped before 3b/3c. Follow the [spec](../Spec.md), especially its runtime/support responsibility tables and interface signatures. Preserve unrelated staged/unstaged work. No prompt wording changes; this record does not authorize another implementation group or live sweep.

## Current implementation checkpoint

- Applied: group 3a's five new runtime classes, extended config adapter, injected runner factory, preserved CLI policy, native continuation selection and updated constructor/mock consumers. The earlier caller/adapter mismatch is resolved; make_codex_runner has no remaining Python consumers or compatibility shim.
- Not applied: typed-reader changes (3b), standalone shared-session command wiring (3c), or the permanent real-client loopback regression (4).
- Validation: **93 passed, 4 subtests passed**; Ruff and scoped diff checks pass. One pytest warning concerns an already-imported support plugin. Results below under test-first evidence are historical, not the current pass count.
- Review remains enabled. The user authorized disabling only for the bounded wiring and its consumer updates; it was restored before checks. No reader bypass, strategy merge or test-suite restructuring was performed.

## 1. Confirm the bounded design and consumers

- [x] Confirm the exact CLI keys against installed Codex 0.164.0 and reproduce wrapper truncation/direct retention offline with local mock endpoints.
- [x] Inspect existing factory selections, launcher dependencies, constants and continuation builders.
- [x] Inventory make_codex_runner, CodexConfigArgumentBuilding.build and shared LiveSessionRequest consumers, including SessionDelegateRunner, standalone workflow/MCP support and artifact-only gate usage. Record them in the spec.
- [x] Search existing selector/naming/matching, JSON decoding, typed event, continuation and construction support. Record actual reuse and the incompatible glob matcher in the spec.
- [x] Document the complete proposed functional split, callable interfaces, construction ownership and known gate findings before another implementation attempt.
- [x] User reviewed the revision and authorized group 3a. Subsequent groups remain separate checkpoints; the spec itself is not implementation authorization.
- [x] Read tests/AGENTS.md before modifying tests or support. Keep DEFAULT_TOOL_OUTPUT_TOKEN_LIMIT as the only shared default; add no global tool-name lists.

Checkpoint: show the spec's responsibility tables and dependency graph. The existing runner execution graph stays intact; its construction function becomes an instance factory. Shared-session lifecycle reorganization remains a separate decision if required.

## 2. Add focused behavioral regressions before production edits

- [x] Extend existing command/process-boundary support so a configured budget and the factory's actual tool selection are checked at the Codex launch. Cover the current hyphenated flow server and legacy's two servers.
- [x] Add failing checks for unselected-server exposure and invalid/ambiguous references, and require native Read not to become an MCP tool.
- [x] Require native guidance through the constructed gate prompt, while preserving the existing deferred builder tests.
- [x] Add native namespaced calls and text-block responses to the existing typed-reader coverage; run historical-format compatibility tests.
- [x] Show the focused failures before changing production. No static constant-equality test or new live suite was added.

Checkpoint: failures must reproduce missing forwarding/routing or format compatibility, not reflect a relaxed fixture expectation.

### Recorded test-first evidence — 2026-10-31

New tests: tests/mcp-server/health/llm/test_codex_session_tool_policy.py and tests/harness/codex_protocol/test_namespaced_calls.py. Reuse the existing offline CLI substitutes, actual factory _ALLOWED_TOOLS values, TOML loader, subprocess launch and ConfigMerger for effective CLI settings. Dedicated support is under testSupport/mcp-server/health/llm/ and testSupport/harness/codex_protocol/fixtures/.

Result: **11 expected failures, 1 passing control**. Missing child allowlists (2), direct routing (2), per-tool budgets (2), restriction of an unselected server (1), rejection of unknown/ambiguous references (2), native gate continuation (1), and namespaced protocol-reader recognition (1). The global nondefault budget reaches the child; its per-tool settings do not. The existing completion parser already preserves direct-call arguments and text blocks.

Existing budget, continuation, prompt-construction and protocol compatibility checks: **24 passed, 2 subtests passed**. No production, workflow prompt, scoring or fixture-expectation edits; no real Codex/model execution. Stop at this checkpoint before implementation.

## 3. Implementation sequence after design review

Before each group: inventory the whole touched class, frontmatter, dependencies and consumers. Construct collaborators at factories, not in business methods. Reuse existing protocols or typed callables; do not add an interface for a dependency-free helper. Check new requirements against the spec before changing code.

### 3a. Complete launcher and configuration as one coherent group

- [x] Add independent CodexMcpNamespaceFormatter and CodexConfigKeyFormatter; inject compiled substitution/matching operations and the existing serializer. Add CodexMcpToolSelector consuming namespace/matcher interfaces. Place these under health/codex/policy/.
- [x] Add CodexMcpConfigArgumentBuilderFactory to assemble those collaborators and the existing JSON adapters. Extend the existing builder to render their results through CodexConfigArgumentBuilding.
- [x] Add CodexRunnerFactory; move the existing construction body from make_codex_runner without changing execution, artifacts or timeout behavior. Remove the replaced module function and update all demonstrated consumers; do not add an unused shim.
- [x] Wire factory.make through select_strategy into CodexRunnerStrategy's existing construction callable. SessionDelegateRunner and make_llm_runner continue using that strategy, without another launch path.
- [x] Complete the partly applied parameter forwarding and preserve --ignore-user-config / --strict-config / authentication isolation on the gate command.
- [x] Emit restrictive enabled_tools for each configured server, direct_only_tool_namespaces and per-tool budgets from actual supplied selections and config values. Preserve unspecified selection behavior. Reject malformed/unknown/ambiguous selections before process launch.
- [x] Update existing runner/command construction tests and command_fixture to use the factories. No fixture classification expectations change.
- [x] Select the unchanged NativeFlowContinuationInstructionBuilder in WorkflowHealthCheckerFactory. Preserve deferred-builder compatibility tests; do not edit either builder's wording.
- [x] Run the existing launch-policy regressions and focused command/budget/continuation tests. Show failures before altering any expected behavior.

Checkpoint: present effective arguments for legacy and aggregate gate, with actual factory selections and a nondefault budget. Resolve the current caller/adapter mismatch before marking this group complete.

### Group 3a recorded results

- Focused files: health/llm/test_codex_session_tool_policy.py, health/llm/test_tool_output_budget.py; hooks/test_hc_codex_runner.py, test_runner_strategy_env.py, test_flow_continuation_instruction_builders.py, test_gate_flow_prompt_builder.py, test_hc_runner_backend_selection.py, test_hc_runner_toml_integration.py; harness/session/test_session_delegate_runner.py (all under tests/mcp-server/), plus tests/harness/session/test_codex_command_parity.py and tests/harness/principle/test_apply_flow_invoker.py.
- Final command: .venv/bin/python -m pytest <the eleven files above> -q --tb=short. Result: **93 passed, 4 subtests passed in 1.34s**. Offline subprocess substitutes only; no paid client execution. Ruff passed for changed runtime, tests and support; scoped git diff --check passed.
- Initial run: 67 passed / 1 failed. The failure was the existing ConfiguredReviewSessionRunner mock's exact factory-call assertion, which omitted the newly forwarded allowed_tools and tool_output_token_limit. Updated it to assert the existing selection and canonical budget; preserved its other assertions.
- Factory selections inspected with budget 32768 (not a new default): legacy docs enables load_fix_for_violation / score_severity; pipeline enables search_codebase / submit_batch_findings / submit_fix. Direct namespaces are mcp__docs and mcp__pipeline. Aggregate gate enables only flow_next under solid-coder-flow-engine, directly exposed as mcp__solid_coder_flow_engine. Every selected tool and the global setting receive 32768. Native Read is not exported as an MCP tool.
- All old construction-function references in Python consumers were updated, including startup live-test imports (test not run). The new production files do not import tests or testSupport. Default budget remains 500000 in defaults/constants.py.
- Gate findings outside scope: requested strategy merging, selection-default refactoring and restructuring existing test classes. Applied only the user-approved wiring/consumer changes under scoped temporary bypass, restored review before checks. New CodexRunnerFactory frontmatter uses service as requested by FM review; its construction role is unchanged.
- Stop here. No 3b/3c implementation, fixture source changes, workflow scoring changes, authored prompt edits or live runs.

### 3b. Separate typed transcript responsibilities

- [ ] Extend CodexToolCallEvent with optional native namespace and namespace-aware identity matching. Keep wrapped-argument parsing in JavaScriptArgumentsParser.
- [ ] Extract CodexToolResponseNormalizer and CodexToolFailureClassifier from existing behavior. Inject typed decoders / JSON boundary operations; do not duplicate response interpretation in the protocol reader.
- [ ] Keep correlation and completion-record construction together in CodexToolCompletionParser. Add complete(call, output, tool); inject normalization and failure-classification callables. Preserve parse/failed behavior for existing callers.
- [ ] Add CodexTranscriptEventCollector and the data-only CodexTranscriptEvents projection. Confine format discrimination to collection; CodexProtocolReader consumes typed grouped events.
- [ ] Add support-only CodexTranscriptReaderFactory to assemble the above. Update existing health/stage readers, protocol verifiers, gate assembly, comparison support and offline tests to receive their parse/failed/collection dependencies at construction. Inspect nested callsites; do not automatically rewrite source-under-test fixtures.
- [ ] Count correlated plain-text direct responses as success, exclude unrelated namespaces, preserve non-workflow failure evidence and unanswered-call handling. Do not weaken terminal-tool/post-completion assertions.
- [ ] Fix frontmatter on the touched support classes in the same group; no model-prompt or workflow edits.
- [ ] Run native, flattened and wrapped transcript regressions, including legacy health/stage readers and gate protocol verification. Use the same saved fixtures and expectations.

Checkpoint: show typed observations for direct and historical formats. New helpers belong under testSupport/harness/codex_protocol/; no production import of test support.

### 3c. Reuse the adapter in explicit shared-session requests

- [ ] Add CodexLiveSessionCommandBuilder under testSupport/harness/session/, injecting the production CodexConfigArgumentBuilding contract. Reuse CodexMcpConfigArgumentBuilderFactory for assembly.
- [ ] Add canonical-default budget field to LiveSessionRequest and populate it from selected profiles where available. Both global and per-tool settings use the request's same value.
- [ ] Supply the command-building callable to CodexLiveSessionRunner through CodexLiveSessionRunnerFactory. Update CodexTestBase, existing command support and the artifact-only LiveGateExecution construction site without launching another session.
- [ ] Preserve plugin bootstrap/configuration without inline MCP inputs; validate explicit MCP/selection inputs through the same adapter. Inspect the environment probe's placeholder input and actual consumers rather than guessing its configuration semantics.
- [ ] Verify budget, allowlist and plugin-isolation behavior through existing offline session subprocess mocks. Add only behavioral coverage for demonstrated gaps; no new suites per rule or model.

Decision checkpoint before writing CodexLiveSessionRunner: its existing setup/install/execution/evidence responsibilities may still trigger SRP. If required, show an exact additional lifecycle split and obtain a design decision first. Do not silently add lifecycle helpers, disable review or spread construction into consumers to avoid the finding.

Checkpoint: show gate versus standalone effective settings and any plugin-supplied-server limitation; claim restrictions only for the configured servers actually governed by this adapter.

## 4. Validate offline

- [ ] Run focused configuration, runner, continuation and typed-transcript tests.
- [ ] Turn the confirmed loopback experiment into a bounded offline regression using the installed client and a scripted local provider, with all URLs restricted to loopback and no real credentials or model requests. Keep test bodies under tests/ and synthetic MCP/provider support under the matching root testSupport/ owner; keep generated files ignored.
- [ ] Compare wrapped control and direct MCP routing with identical model metadata and synthetic payload. Inspect actual registered tool definitions and the next captured provider request: all expected rows/sentinels retained, no truncation marker, unused tool excluded. No pragma is supplied.
- [ ] Check a nondefault per-tool budget through the real boundary, preserving truthful unavailable capture and error diagnostics.
- [ ] Run relevant import/lint checks and diff checks. Record pre-existing unrelated failures without refactoring them.

Checkpoint: report exact commands, tool identity/allowlist, retained-content evidence and remaining limitations. Configuration parsing alone is insufficient evidence of routing.

## 5. Live confirmation only after explicit authorization

- [x] Show collection of the same four existing default Codex cases; no new suite or implicit sweep.
- [x] Use the existing shared runner/profile and unchanged fixture-owned expectations. Begin with a controlled case if the user requests it; do not start paid sessions from this plan alone.
- [x] Report actual gate outcome separately from test status, tokens (including cache scope), model turns, elapsed time, artifacts, workflow completion and truncation markers.
- [x] Show any mismatch before changing prompts, source fixtures, expectations or scoring. Keep existing legacy/protocol and fixture-coverage defects separate from this transport fix.

### Authorized live evidence — 2026-10-31

Command: .venv/bin/python -m pytest tests/integration-tests/test_live_cases.py --live --model codex -q -s --tb=short. Explicit collection contained the same four cases. The initial sandbox attempt failed before model execution on ~/.solid-coder audit-directory permissions; the subsequent elevated run produced the actual comparison below. No source, prompt, expectation or scoring edits during execution.

| Case | Test | Gate outcome | Total tokens | Turns | Seconds |
|---|---|---|---:|---:|---:|
| Legacy / fixture-1 | Failed | Denied violations; post-findings load_fix_for_violation / submit_fix calls failed the protocol assertion | 236318 | 6 | 233.9 |
| Legacy / fixture-2 | Passed | Allowed | 85059 | 3 | 22.5 |
| Aggregate / fixture-1 | Failed | Blocked incomplete workflow after three rejected aggregate-address submissions | 512906 | 10 | 271.8 |
| Aggregate / fixture-2 | Failed | Blocked incomplete workflow after unexpected top-level CatalogEntryWriter (line 6) tool argument | 40540 | 2 | 17.1 |

Each case captured one session. Tokens include cached input; turns use the existing distinct cumulative-token-update counter. No truncation markers were found in captured tool-output events. All MCP calls were direct. Aggregate fixture-1 also used exec for discovery and shell reads; discovery returned no wrapped MCP tools, and one read attempted the unwritten target path. These extra turns and submission retries remain separate overhead.

Before-run totals, turns and seconds respectively: legacy-1 254201 / 7 / 175.9; legacy-2 204646 / 7 / 62.7; aggregate-1 314986 / 7 / 320.2; aggregate-2 122232 / 5 / 62.6. Lower usage on incomplete runs does not establish successful review coverage.

Metrics IDs under .solid-coder/.artifacts/test/live-cases/: 2f0fff09d03a4b13b4e0c49f63868caf, 9a2029f2524a4fd2ae6cd6dd6a535459, 242784f4080041d082beb33bfd2fe507, deea120af7cb4a3bbf230cb794ce6e3b. The local spec077-comparison-20261031.md report links their captured gate responses and transcripts. Artifacts remain ignored development output, not committed spec resources.

Preflight reproduced the known 3b namespaced-reader failure (1 failed / 18 passed). The default gate uses the completion parser, which passed its direct-response checks; the failing protocol reader is used by standalone workflow debugging. Do not mark that compatibility requirement complete because the gate ran.

## Completion

### Combined commit checkpoint — 2026-10-31

The user authorized combining the already staged repository/test reorganization and budget fix in one commit, and explicitly required normal formatting/lint/test checks without skips. The combined change is staged; **no commit was created**. Author/committer identity was verified as the user's global identity, not the test fixture identity.

Normal pre-commit ran SwiftFormat/SwiftLint and Ruff. Ruff reported 218 applied fixes but seven unresolved findings: B008 in code_health_check_service.py, PERF102 in live_selection/catalog.py, F841 in legacy_health_comparison_e2e_live_base.py, and four SIM117 findings in test_metrics.py / test_codex_live_session_runner.py. The failed hook also encountered an unstaged-patch restoration conflict. Its changes were rolled back; the original staged content was verified against a saved index, and the original contents of all 20 unstaged files were restored and byte-verified from the recovery backup. The existing shared-budget assertion update in test_codex_live_session_runner.py was then included in the staged budget changes.

The normal offline task was run separately because pre-commit prevented the commit-msg test job from starting. It stopped on the known 3b failure; its two remaining test groups were subsequently run explicitly, with no live calls or exclusions beyond the normal task arguments:

| Offline group | Passed | Subtests | Other |
|---|---:|---:|---|
| Engine/workflows | 1096 | 145 | |
| MCP server | 1517 | 144 | 4 skipped |
| Harness/hooks/integration/MCP/shared | 281 | 20 | 1 failed: test_native_namespace_identifies_only_the_workflow_call |
| Scripts | 252 | 66 | |
| Apple build/skills/version bumper | 297 | 0 | |
| Total | 3443 | 375 | 1 failed, 4 skipped |

The failing reader assertion remains flow_next_attempts == 1 versus actual 0. No reader implementation, fixture classifications or prompt wording were changed to pass the commit checks. Resolve the lint findings and pending reader regression before retrying the normal commit; do not skip hooks. Recovery files and the main test log are ignored artifacts under .solid-coder/.artifacts/test/commit-checkpoints/20261031T174245Z/.

### Lint follow-up — 2026-10-31

The seven requested Ruff findings are resolved. CodeHealthCheckService is shared by both gate modes, so no legacy exception was added: session_scope is now required and CodeHealthCheckServiceFactory supplies the existing preserve_session_type callable. Production and test constructors use that factory. Catalog iteration uses values(), the unused health_directory assignment is removed, and nested contexts are combined in the four reported tests. An additional safe SIM117 case in the same metrics file was also combined.

The user authorized disabling write review only for these blocked lint/constructor edits; review was restored before testing. The Git hooks were not bypassed. Focused checks passed: **99 tests**. All five normal offline groups were checked again: **3443 passed, 375 subtests passed, 4 skipped, 1 failed**, with only the same pending 3b namespaced-reader failure.

The normal combined commit was retried with full hooks. Ruff fix/format/check all passed, but SwiftLint reported **52 fixture violations**, including legacy_objc_type, type_contents_order, discouraged_default_parameter and let_var_whitespace. No fixture semantics or expectations were changed to remove those signals. Lefthook again encountered a hidden-unstaged-patch restoration conflict, this time in live_gate_result_verification.py. The saved index was verified unchanged and all 19 separately unstaged files were restored and byte-verified. The automatic formatting changes were rolled back with that failed hook; the scoped Ruff rule check still passes on the restored working tree.

No commit was created. The requested fixes are staged; remaining commit blockers are SwiftLint fixture policy/findings and the pending reader regression. Git logs, the main offline test log and recovery data are under .solid-coder/.artifacts/test/commit-checkpoints/20261031T195557Z/. No live runs or prompt wording changes during this follow-up.

- [x] Factory selection reaches the actual child session in both gate modes.
- [x] Required MCP tools are directly exposed with the configured budgets and compatible continuation guidance.
- [ ] Existing typed readers accept both direct namespaced and historical formats.
- [ ] Offline regressions pass with no production/test-support packaging dependency.
- [x] Any separately authorized live evidence is reported without claiming that correct transport fixes unrelated classifications or fixture coverage.

