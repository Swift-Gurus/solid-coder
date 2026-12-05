# SPEC-077 execution plan

## Final checkpoint — 2026-11-02

**SPEC-077 is complete for the tool-selection/output-budget transport defect.** The user authorized step 4 after group 3c and its offline validation were complete. Historical paused/red-test notes below are superseded by this checkpoint. The [spec](../SPEC-077.spec) and [handover](../../../../../../../../../../.claude/docs/handover-spec077-3c-lifecycle.md) distinguish transport validation from unrelated live gate and deployment issues.

- Completed the existing production-policy, typed-reader and shared-runner integration from groups 3a–3c.
- Added three permanent offline real-client regressions under `tests/integration-tests/mcp/transport/test_codex_tool_output.py`; support mirrors the boundary under `testSupport/integration-tests/mcp/codex_tool_output/`.
- Reused both production command builders and the actual policy adapter; reused CodexSessionProcess/Execution/OutputWriter, artifact creation, production MCPServerFactory, JSON adapters and content hashing.
- New support stages anonymous unchanged model metadata and synthetic payloads, configures a loopback-only provider, coordinates the probe and reads the captured provider boundary. Fake provider/MCP scripts and metadata stay in the owning fixtures directory.
- Real client: `codex-cli 0.164.0`, selected metadata `gpt-5.6-terra` / `code_mode_only`. No model-catalog override setting, real credentials, external inference, fixed sleeps or exec pragma.
- Both gate/shared commands expose only the selected synthetic MCP tool. Direct namespace `mcp__probe_flow` exposes `flow_next`, excludes `unused_probe` and preserves the full payload and all 3000 row IDs/sentinels. Wrapped controls retain 1210 rows and lose the middle sentinel despite global/per-tool 500000 budgets.
- Nondefault real-boundary checks isolate per-tool precedence: tool/global 65536/2048 retains all 3000 rows; tool/global 2048/65536 retains 305 rows and reports truncation.
- Each run records exact command, raw provider requests, model metadata, payload, MCP calls and process diagnostics in ignored artifacts. Missing Codex is an explicit unavailable-coverage skip; incomplete captures/client failures fail with retained diagnostics.
- Final `mise run test`: **3461 passed, 375 subtests passed, 4 existing skips**, 193.05 seconds. Group counts: 1096 / 1523 / 293 / 252 / 297; subtests: 145 / 144 / 20 / 66 / 0. Focused policy/lifecycle/transcript/transport: **260 passed, 36 subtests**, 10.67 seconds. Scoped Ruff, formatting and whitespace checks pass.
- Public package smoke coverage confirms tests/testSupport are excluded. No step-4 production code, workflow prompts, scoring, existing review expectations, review configuration or tool-name constants changed. No additional real-model live runs. The user subsequently authorized the SPEC-077 checkpoint commit with normal hooks; no push is authorized and the separate review-context guard/SPEC-076 draft remain outside this commit.
- The cached loaded plugin remains 1.7.24 without the separate context guard. The latest authorized aggregate smoke completed but failed ISP coverage. Neither deployment nor SPEC-076 coverage is closed by these transport checks.

Exact validation commands:
```sh
mise exec -- python -m pytest tests/integration-tests/mcp/transport/test_codex_tool_output.py -q -s --tb=short
mise exec -- python -m pytest tests/mcp-server/health tests/harness/session tests/harness/codex tests/harness/codex_protocol tests/integration-tests/mcp/transport -q --tb=short
mise run test
```

Reports: `.solid-coder/.artifacts/test/spec077-loopback/validation.json`, `offline-completion.log`; session evidence: `.solid-coder/.artifacts/test/codex/e2e/offline-transport/`. Temporary exploratory scripts were removed. No further implementation group is pending in SPEC-077.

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

- [x] Extend CodexToolCallEvent with optional native namespace and namespace-aware identity matching. Keep wrapped-argument parsing in JavaScriptArgumentsParser.
- [x] Extract CodexToolResponseNormalizer and CodexToolFailureClassifier from existing behavior. Inject typed decoders / JSON boundary operations; do not duplicate response interpretation in the protocol reader.
- [x] Keep correlation in CodexToolCompletionParser and construction in the user-approved CodexToolCompletionBuilder. Consumers receive parser.parse and classifier.failed separately; the parser has no complete/failed facade methods.
- [x] Add CodexTranscriptEventCollector and the data-only CodexTranscriptEvents projection. Confine format discrimination to collection; CodexProtocolReader consumes typed grouped events.
- [x] Add support-only CodexTranscriptReaderFactory to assemble the above. Update existing health/stage readers, protocol verifiers, gate assembly, comparison support and offline tests to receive their parse/failed/collection dependencies at construction. Inspect nested callsites; do not automatically rewrite source-under-test fixtures.
- [x] Count correlated plain-text direct responses as success, exclude unrelated namespaces, preserve non-workflow failure evidence and unanswered-call handling. Do not weaken terminal-tool/post-completion assertions.
- [x] Fix frontmatter on the touched support classes in the same group; no model-prompt or workflow edits.
- [x] Run native, flattened and wrapped transcript regressions, including legacy health/stage readers and gate protocol verification. Use the same saved fixtures and expectations.

Checkpoint: direct namespaced calls are recognized without consuming unrelated-server responses; direct plain text succeeds while unconfirmed exec text still requires matching server evidence. Protocol helpers belong under testSupport/harness/codex_protocol/; timing helpers stay with transcript comparison support. No production import of test support.

### Group 3b completed — 2026-11-01

- Shared parsing, normalization, failure classification, completion construction, typed collection and factory assembly are wired into both legacy and workflow test consumers. The factory centralizes shared construction in one method returning CodexTranscriptReaderComponents; existing caller-facing factory methods remain.
- Legacy health submission interpretation is unchanged. The proposed extra legacy submission classes were not added. The user authorized a scoped review bypass for bounded legacy wiring, then explicitly extended it only to constructor/import updates in TestCodexProtocolReader, TestCodexReviewStageEvidenceReader and SolidReviewComparisonE2ELiveBase. Review was restored after each bounded patch and was enabled for tests. No persistent exclusions or config changes were introduced.
- Comparison timing reuses CodexReviewStageEvidenceReader.startup. CodexReviewStageBoundaryReader owns interval selection; CodexTokenUsageWindowSelector supplies bounded usage for both stage and startup. The existing whole-transcript usage reader remains unchanged.
- NormalizedCodexToolResponse preserves MCP-envelope confirmation. Direct native responses can be plain text; exec-wrapped plain text remains unconfirmed without an MCP envelope or matching completed server/session evidence. The first focused run exposed two existing wrapper-evidence regressions (82 passed, 2 failed); fixed shared completion metadata without changing either assertion. Final focused result: **84 passed, 16 subtests passed**.
- Full command: mise run test. All five configured groups passed: engine/workflows **1096 +145 subtests**; MCP server **1517 +144 subtests, 4 skipped**; harness/integration/shared **282 +20 subtests**; scripts **252 +66 subtests**; Apple/skills/version bumper **297**. Total: **3444 passed, 375 subtests passed, 4 existing skips** in 287.72 seconds. One existing pytest plugin import warning remains.
- Saved-run checks (no model execution): legacy fixture-2 retained one successful submission across seven principle families; incomplete aggregate fixture-2 yielded one flow_next attempt, one failed response, zero successful continuations and no inferred completion.
- Ruff safe fixes/format/check passed for 31 Python files. git diff --check passed. No production runtime, public workflow, prompt wording, scoring or fixture-expectation changes. No live runs or new commit in this group. The prior combined commit remains 3f9839b4.
- Offline log: .solid-coder/.artifacts/test/commit-checkpoints/spec077-3b-offline.log. The parked patch and pending-decision records below are historical; the core is now applied and wired. **Stop before group 3c and the permanent loopback regression.** SPEC-077 remains in-progress.

### 3c. Reuse the adapter in explicit shared-session requests — complete offline

Historical test-first checkpoint — 2026-11-01: extended the existing command parity fixture to capture parameterized requests at the mocked process boundary and resolve effective CLI settings using the existing ConfigMerger. The four new cases fail as expected; the three existing controls pass. Failures: inline MCP selection is ignored, nondefault budgets are absent from LiveSessionRequest (two launch modes), and unknown explicit servers are not rejected. No model execution or prompt edits.

Applied independently: CodexLiveSessionCommandBuilder, the request's canonical-default budget field, and CodexLiveSessionRunnerFactory. A direct offline builder control passed with the production adapter: 32768 global/per-tool budget, selected direct namespace, closed unselected server, and preserved plugin config loading. That intermediate integration regression is now green.

Initial review checkpoint (superseded): the runner patch was rejected and NOT written. It only injected artifact creation / command composition and replaced the inline argv in _execute_process. Review demands a broader split of existing setup, plugin provisioning, execution, and static artifact/evidence capture. User decision requested: scoped bypass for bounded wiring/constructor updates, or review the lifecycle split first. Review remains enabled; no bypass is inherited from 3b.

If the lifecycle alternative is selected, the additional scope is four roles: setup (_write_config, _link_auth and child environment), provisioning (_install_plugin and copied-config trust), execution (_execute_process, _execute and result/session-ID reading), capture (_preserve_runtime and _write_execution_evidence). The runner retains sequencing, timing, failure propagation and cleanup. Factories would supply callable capabilities; existing private-method test patches would move to those injected capabilities with the same assertions. Artifact-only gate capture would receive setup/capture capabilities without starting a session. This was the initial alternative; the later lifecycle decision below approved it, and it is now implemented.

- [x] Add CodexLiveSessionCommandBuilder under testSupport/harness/session/, injecting the production CodexConfigArgumentBuilding contract. Reuse CodexMcpConfigArgumentBuilderFactory for assembly.
- [x] Add canonical-default budget field to LiveSessionRequest and populate it from selected profiles where available. Both global and per-tool settings use the request's same value.
- [x] Supply the command-building callable to CodexLiveSessionRunner through CodexLiveSessionRunnerFactory. Update CodexTestBase, existing command support and the artifact-only LiveGateExecution construction site without launching another session.
- [x] Preserve plugin bootstrap/configuration without inline MCP inputs; validate explicit MCP/selection inputs through the same adapter. Inspect the environment probe's placeholder input and actual consumers rather than guessing its configuration semantics.
- [x] Verify budget, allowlist and plugin-isolation behavior through existing offline session subprocess mocks. Add only behavioral coverage for demonstrated gaps; no new suites per rule or model.

Lifecycle decision — 2026-11-02: user authorized fixing the shared runner structure after the actual review findings were shown. Apply the setup/provisioning/execution/capture split recorded in the spec, keep orchestration and failure cleanup in the runner, and migrate the existing assertions to their owners. Factory assembly supplies typed callables; no lifecycle review bypass. Inspect/reuse existing adapters and models as recorded in the spec. Stop before the permanent real-client transport regression; no live runs or prompt changes.

Checkpoint: show gate versus standalone effective settings and any plugin-supplied-server limitation; claim restrictions only for the configured servers actually governed by this adapter.

## 4. Validate offline

- [x] Run focused configuration, runner, continuation and typed-transcript tests.
- [x] Turn the confirmed loopback experiment into a bounded offline regression using the installed client and a scripted local provider, with all URLs restricted to loopback and no real credentials or model requests. Keep test bodies under tests/ and synthetic MCP/provider support under the matching root testSupport/ owner; keep generated files ignored.
- [x] Compare wrapped control and direct MCP routing with identical model metadata and synthetic payload. Inspect actual registered tool definitions and the next captured provider request: all expected rows/sentinels retained, no truncation marker, unused tool excluded. No pragma is supplied.
- [x] Check a nondefault per-tool budget through the real boundary, preserving truthful unavailable capture and error diagnostics.
- [x] Run relevant import/lint checks and diff checks. Record pre-existing unrelated failures without refactoring them.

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

### Combined commit completed and 3b checkpoint — 2026-11-01

#### Follow-up: revised core approved; additional reader design decision pending

The user approved the revised parser/correlation-only and completion-builder split. Write review accepted CodexToolCompletionBuilder and the revised CodexToolCompletionParser; native namespace identity and injected JavaScript argument parsing changes also passed. Recorded-native-response checks passed for namespace matching, call-ID correlation, preserved arguments/text and success classification.

The consumer patch was rejected atomically and was not written. CodexProtocolReader first required separating existing comparison startup analysis. A standalone startup helper was then rejected as duplication of CodexReviewStageEvidenceReader. Reusing the existing comparison reader exposed further existing structure findings: its static boundary helpers and usage scan require collector/token-reader delegation. CodexHealthReviewTranscriptReader was separately blocked on mixed native-event decoding, submission construction, success evaluation and file-name collection. These exceed the reviewed parser/builder split; the user has been asked whether to see that additional design or authorize the reader splits using existing capabilities. No review bypass was used.

The accepted core constructor changes were parked under ignored commit-checkpoints/spec077-approved-parser-builder-core.patch, then the two currently used files were restored to their committed versions to keep historical consumers usable while the design decision is pending. CodexToolCompletionBuilder and the independent extractions remain as untracked support work. No factory, protocol-reader or consumer wiring has landed; 3b remains incomplete. No live runs, prompts, scoring or fixture expectations changed.

The combined repository/test reorganization, configured output budgets and existing SPEC-075 SourceKit fixes were committed as `3f9839b4e314ee0c66a822b1553f3ec51403ccc4`. Every normal Git hook ran: SwiftFormat, SwiftLint, Ruff, branch/message validation and all five offline test groups. Results: **3442 passed, 375 subtests passed, 4 skipped**. No hooks were bypassed. The normal message hook supplied the branch-based subject; the commit body records the combined scope. No push was performed.

Hook validation used an isolated staged-tree clone to preserve separately pending work. Three wiring corrections were required: remove obsolete tests/hooks and tests/mcp directory arguments, initialize existing runtime compatibility paths in isolated pytest subprocesses, and explicitly register the SPEC-075 gate_result fixture. The validated commit was then integrated into the original branch after checking its HEAD, staged tree and lack of unstaged tracked changes. Pending untracked SPEC-076 docs and the 3b regression were preserved.

3b has started but is incomplete. Applied independent support extractions: CodexToolResponseNormalizer, CodexToolFailureClassifier, CodexTranscriptEvents, CodexTranscriptLineDecoder and CodexTranscriptEventCollector. The line decoder is a small write-review-requested separation from grouping; its typed callable dependencies are recorded in the spec. Independent checks against the recorded native responses matched the existing parser. Historical transcript checks: **31 passed, 16 subtests passed**.

Write review rejected the approved completion-parser patch with SRP-2/SRP-3, demanding additional separation of correlation, completion construction and failure delegation. This conflicts with the approved design's explicit choice to retain correlation and completion construction together. The parser patch was not written. The partially wired event-model change was parked and restored to the committed version, keeping historical consumers usable. A user decision is pending: review an expanded split or authorize a scoped bypass for the bounded approved parser patch. Review remains enabled. No live runs, prompt wording changes or workflow scoring changes occurred.

The following older checkpoint sections describe earlier unsuccessful attempts, not the current commit state.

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
- [x] Existing typed readers accept both direct namespaced and historical formats.
- [x] Offline regressions pass with no production/test-support packaging dependency.
- [x] Any separately authorized live evidence is reported without claiming that correct transport fixes unrelated classifications or fixture coverage.

