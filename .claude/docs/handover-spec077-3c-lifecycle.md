# SPEC-077 — transport implementation complete

Updated 2026-11-02. Groups 3a–3c and the permanent step-4 real-client loopback regression are complete. SPEC-077 is done for its transport scope. Existing live gate coverage and installed-plugin deployment issues remain separate.

## Authorization and working tree

- Step 4 was explicitly authorized after group 3c. Its implementation and validation used local scripted responses only, with no external inference or prompt/scoring changes. Separate earlier authorized live/probe results are recorded below. The user subsequently authorized the SPEC-077 checkpoint commit with normal hooks. No push is authorized.
- Write review stayed enabled; `.solid-coder/config.toml` is unchanged. No 3c bypass was used.
- Previous checkpoint: `3f9839b4`. The user authorized committing SPEC-077 groups 3b/3c/4 with all normal hooks. The separate review-context validation fix and unrelated SPEC-076 draft are preserved outside this commit. The guard files are temporarily shelved for isolated validation and must be restored byte-for-byte afterward.
- Follow the [execution plan](../../.agents/specs/SPEC-001-solid-coder/features/SPEC-036-bundled-solid-workflows/subtasks/SPEC-050-health-check-mode-selection/bugs/SPEC-077-codex-session-tool-policy/resources/ExecutionPlan.md). SPEC-077 has no remaining implementation group. Further real-model runs or deployment require their own task authorization.

## Step 4 — complete

- Tests: `tests/integration-tests/mcp/transport/test_codex_tool_output.py`; support: `testSupport/integration-tests/mcp/codex_tool_output/`.
- Reuses the production gate/shared command builders, policy adapter, session process/execution/output capture, artifact creator, JSON/hash adapters and MCPServerFactory.
- Uses the installed Codex 0.164.0, anonymous unchanged selected-model metadata, isolated credential-free homes, a loopback-only scripted Responses endpoint and synthetic MCP output. No external inference, model-catalog override setting, exec pragma or fixed sleeps.
- Both command paths: direct MCP preserves the complete payload, 3000/3000 row IDs and all sentinels; wrapped control retains 1210/3000 rows and loses the middle sentinel at the same 500000 budgets. Actual tool definitions exclude the unused MCP tool.
- Nondefault per-tool precedence: tool/global 65536/2048 retains 3000 rows; tool/global 2048/65536 retains 305 rows and reports truncation.
- Three permanent tests pass. Focused policy/lifecycle/transcript/transport: 260 passed, 36 subtests. Final full `mise run test`: **3461 passed, 375 subtests passed, 4 existing skips**, 193.05 seconds. Ruff, scoped formatting and whitespace checks pass. No step-4 production/workflow/scoring changes.
- Capture includes exact argv, raw initial/follow-up provider requests, payload, metadata, actual MCP invocation and client diagnostics. Missing client skips explicitly; capture/client failures fail with diagnostics.
- Reports: `.solid-coder/.artifacts/test/spec077-loopback/validation.json` and `offline-completion.log`; per-session evidence under `.solid-coder/.artifacts/test/codex/e2e/offline-transport/`.

## Completed 3c work

- The shared Codex runner uses the production configuration adapter, actual allowed tools and the selected profile's output budget. The canonical default remains in `mcp-server/defaults/constants.py`; no tool-name constants were added.
- `CodexLiveSessionRunnerFactory` assembles the independent setup, provisioning, execution/result and capture capabilities. The runner coordinates sequencing, failure propagation and unconditional cleanup. Artifact-only callers use capture services without launching another session.
- Parent identity, backend selection and flow-instruction formatting are independent context capabilities. Profile-backed execution uses the existing model loader, profile environment, MCP profiles and `LiveSessionRunning`.
- The original lifecycle regressions now live with their owning capabilities under `tests/harness/session/codex/`, with support under `testSupport/harness/session/codex/`. The obsolete environment probe was removed; its stop-integration consumer uses the shared prepared-environment fixture.
- Legacy comparison support is separated into preparation, scoped environment, execution, capture, prompt fingerprinting and result verification. The previously failing capture test now preserves startup/runtime files and health output after checker failure, restores CODEX_HOME and CLAUDE_PROJECT_DIR, and retains the original failure. The prompt fingerprint uses the shared typed transcript decoder and existing content hasher.
- Flow routing, dynamic inclusion and collection metric assertions delegate through one parameterized protocol entry point. Existing case IDs and expectations remain; the existing case-argument mechanism selects scenarios.
- Session scoping and catalog checks use the shared profile path and production event parser. Catalog fixture staging and assertions are separate capabilities.
- Co-located metric checks use the generic workflow executor. Stop enforcement uses the existing workflow test base and formatter callback; separate Codex/Claude test classes were replaced by backend-selected case data, retaining the Codex-specific denial and no-legacy-tool assertions.
- Generic capture selects the new canonical run, preserves its complete tree, and verifies child-session ownership. Corrupt event records fail complete-parse validation. Three offline filesystem regressions cover complete capture, corruption with retained evidence and wrong-session rejection.
- Every remaining live request-construction site delegates to shared profiled execution. Other direct requests are offline fixtures/tests. There are no remaining calls to removed Codex runner private methods.
- No additional scenario-model field or parallel stop prompt formatter was needed: the existing instruction callback supports the unchanged stop instruction.

## Validation

`mise run test` completed all five configured offline groups in 202.29 seconds:

| Group | Passed | Passing subtests | Skipped |
|---|---:|---:|---:|
| Flow harness and workflows | 1096 | 145 | 0 |
| Production server | 1523 | 144 | 4 |
| Harness, integration and shared | 290 | 20 | 0 |
| Scripts | 252 | 66 | 0 |
| Apple build, skills and version tooling | 297 | 0 | 0 |
| Total | 3458 | 375 | 4 |

Focused session/workflow/legacy/selection checks: 87 passed. Affected Ruff checks, formatting checks and `git diff --check` pass. One existing pytest warning concerns an already-imported support plugin.

Collection only, with no session execution:
- Codex defaults: exactly four health/write gate cases, legacy and aggregate flow-engine for fixture-1 and fixture-2.
- Codex protocol debugging: 15 cases.
- Claude protocol debugging: 12 cases.

The rendered stop prompt and moved stop/co-located workflow fixtures match the committed originals exactly. Both extracted collection metric workflows also match after the existing dedent operation.

Validation evidence: `.solid-coder/.artifacts/test/spec077-3c/offline-validation.json` and `offline-completion.log`. Temporary source drafts were removed.

## Review-context validation fix carried into this checkpoint

The reviewer once submitted to an incorrect audit directory: expected `health-60ea8282-babe-4eb5-828a-75d22afde6c7`, submitted `health-60ea8282-babe-4eb5-828a-75f3-82c1-96406839d970`. The correct directory was in the child prompt; why the model substituted the suffix remains unproven. Evidence is in the project `codex-execution.log`, lines 35240–35243.

The concrete server defect was accepting a submission after context lookup returned no valid context. The applied `RequiredHookContextLoader` decorator rejects absent, malformed or unowned context; the MCP boundary returns `invalid_hook_context` before persistence. Health sessions opt into enforcement, the legacy MCP profile declares the existing session marker, and the Codex adapter forwards configured server environment values. Standalone defaults and independent valid requested contexts remain supported; no global active-review pointer is used.

Six focused regression cases cover rejection without writes, retry, malformed/mismatched contexts, independent contexts, compatibility and composed launch configuration. The earlier focused result was 63 passed; the complete offline run above includes this fix. Loaded-plugin activation and real-model retry behavior have not been verified. No audit findings were copied between directories.

## Separate open issues

- The latest authorized Codex fixture-2 smoke: legacy passed (84999 tokens, 3 turns, 22.7s); aggregate completed COMPLIANT with no rejected submissions but failed its required-ISP result assertion (343130 tokens, 12 turns, 72.5s). ISP deliberately skips classes; the live assertion requires all seven families. Existing offline applicability coverage and live coverage expectations conflict. Do not weaken the assertion or claim a live aggregate pass.
- SPEC-076 remains a draft: fixture-2 reviews one primary class while case-specific extracted components are only context. The full reviewed-subject inventory/parity work has not been implemented.
- A direct probe through the connected plugin accepted the wrong directory and then accepted the correct retry. Cached plugin 1.7.24 lacks RequiredHookContextLoader. The checkout guard's six regression cases pass, but updated health-session enforcement has not been exercised through the loaded plugin. The normal connected endpoint is not a substitute for a health-session test.
- Loaded-plugin probe evidence: `.solid-coder/.artifacts/test/review-context-loaded-plugin/probe-0dl0_z3r/probe-result.json`.
- Do not treat completed transport validation as proof of live review correctness or installed-plugin deployment. No further SPEC-077 implementation is pending.
