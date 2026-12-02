# Production child Stop enforcement — completed offline

## Status and boundaries

Implementation and offline validation are complete. The user subsequently authorized five Codex live tests; their results are recorded below. Write review remained enabled. No plugin release, staging or commits were performed. Existing unrelated working-tree changes were preserved.

Workflow/review/classification prompts, scoring and rule expectations were not changed. The user separately approved correcting only the new Stop test instruction to use the engine-returned first instance ID.

## Historical cause

- `44732b8b` (recorded August 7): replaced the generated Codex profile with inline MCP configuration and `--ignore-user-config`, without transferring Stop registration.
- `8f688d50` (September 11): introduced isolated aggregate write reviews without binding their explicit run IDs into Stop enforcement.
- `dc2a12da` (October 23): deleted the already-unused profile code; it was not the original disconnect.
- November 5 completed voluntarily. November 6 exposed the gap when the model ended with candidate reviews pending. The parent gate correctly denied that incomplete run.

## Runtime outcome

- `WorkflowRunnerCreating.make(run_id)` defers child construction until startup returns the server-created isolated run ID. Generic `ClaudeRunning.run(prompt, timeout)` is unchanged.
- The Codex production child explicitly enables hooks and registers only the existing Stop entry point, using the current Python, absolute script path, `--run-id`, and the existing 1200-second timeout. Existing MCP selections, output limits and isolated configuration are retained.
- `ExistingWorkflowRunnerFactory` preserves Claude/local launch behavior; their strategy files were not changed.
- `on_stop.py` accepts an optional explicit run ID. Bound children use the existing flow evaluator/gate/attempt recorder rather than legacy submission or notification handlers. Normal unbound dispatch remains intact.
- Bound repeated stops are evaluated even when stop_hook_active is true. Existing attempt exhaustion terminates repeated refusal to advance. Invalid explicit targets block diagnostically instead of falling back to an active run.
- Stop applicability/evaluation collaborators were split by responsibility; existing demonstrated imports remain supported.
- `HookEventReader` receives its input source and existing JSON loader. The Stop and permission-request entry points both supply these dependencies; empty/invalid JSON behavior is preserved.
- The canonical `SubprocessAdapter` supports optional environment snapshots, additional arguments and raw/partial output capture while retaining default tuple/timeout contracts. The former duplicate `common.run_cmd` body is now a compatibility alias for its demonstrated SkillRunner consumer.

## Test organization and selection

- The existing shared Codex session runner is reused. Its public factory delegates component assembly through a protocol-backed collaborator; default lifecycle, authentication, tool selection and usage capture remain intact.
- Production-child tests inject the existing subprocess boundary for capture; no parallel capture adapter or new general runner was added.
- `LiveCaseCatalog` delegates configured entries, dynamic module discovery, fixture-derived rule/gate cases and default protocol case construction to focused collaborators. Existing case IDs, methods, fixtures, settings and ordering were compared with the pre-extraction inventory and match.
- Model selection remains explicit. Codex defaults collect five cases: legacy fixture-1/2, aggregate fixture-1/2, and stop:production-child. Claude defaults remain four. Explicit mode/fixture filters preserve their previous scope.
- The new Stop contract performs no pre-write review. The established four single-write gate cases remain the four pre-write hook invocations.
- The new test requires actual Stop denial before the second step completes, one child session and isolated run, matching flow_next run IDs, continuation after feedback, terminal completion, and no legacy/extra tool calls. Completion without denial fails.
- Existing metrics capture supplies tokens, model turns, timing and artifacts on live success/failure. The subsequently authorized live execution is recorded below.
- Deterministic model response items and the test-specific instruction are under `testSupport/integration-tests/hooks/stop/production_child/fixtures/fixture-1/`; they are transport fixture data, not new case manifests or classification expectations.
- Failure diagnostics retain shared runtime capture and report the durable canonical run-event path. Successful runs use the unchanged directory preserver.

## Regression evidence

Before production changes: six failures and two compatibility passes reproduced missing run-aware launch and ineffective isolated Stop handling.

Additional adapter regressions first showed two failures and one default-compatibility pass. The unchanged retry of their valid metadata was explicitly authorized after a false reviewer finding; the production frontmatter parser and saved reviewer prompt both confirmed the exact matching name.

Actual-client offline proof uses the installed Codex CLI, a credential-free loopback Responses provider, real MCP dispatch and the real Stop process. It passes with:
- One child transcript and one isolated run.
- Zero child flow_start calls; two flow_next calls.
- Zero failed or unanswered tool calls.
- Ordered events: first step completed → premature-stop attempt recorded → second step completed → run completed.
- Stop denial reaches the same client before continuation.

Latest proof from the full offline run:
`.solid-coder/.artifacts/test/codex/e2e/stop/production-loopback/20261107T161447Z-d4e94285`
Run ID: `3732b4c35eaa4243a5e4b67ad47c971a`.

## Completed validation

Normal `mise run test` completed every group:
- Harness/workflows: 1097 passed, 151 subtests.
- Remaining MCP server: 1532 passed, 146 subtests, 4 existing skips.
- Shared harness/integration: 319 passed, 28 subtests.
- Scripts: 252 passed, 66 subtests.
- Apple/skills: 297 passed.

Total: **3497 passed, 391 subtests, 4 existing skips**, 205.34 seconds. One existing assertion-rewrite warning remains.

Complete log: `.solid-coder/.artifacts/test/stop-enforcement/offline-tests.log`.

Also passed:
- Catalog/selection checks and exact before/after inventory comparison.
- Real-client loopback Stop proof, including the corrected API instance addresses.
- All eight copied-package MCP endpoints, all ten hook startups and invalid-config denial on both host layouts.
- Repository-wide Ruff lint and git diff --check.
- Formatting of changed files.

Repository-wide format checking reports 42 files, all byte-for-byte identical to HEAD. This is baseline formatting debt (including Markdown snippets); it was not changed or excluded.

The full run caught two implementation mistakes that were corrected without weakening assertions: a missed HookEventReader constructor caller in on_permission_request.py, and a reused fixture filename. Original module-4.py was restored exactly; selection tests reuse the existing inert case builder rather than adding another duplicate stub.

## Authorized live validation — November 7

Executed Stop first, then two legacy cases, then two aggregate cases, once each. Model: gpt-5.6-terra. No source, prompt, scoring or expectation changes during these runs.

| Case | Result | Tokens | Turns | Seconds |
|---|---|---:|---:|---:|
| Stop enforcement | Passed | 84,922 | 6 | 28.010 |
| Legacy fixture-1 | Passed; denied | 199,488 | 5 | 304.111 |
| Legacy fixture-2 | Passed; allowed | 114,714 | 4 | 78.097 |
| Aggregate fixture-1 | Failed; incomplete review denied | 751,143 | 9 | 402.651 |
| Aggregate fixture-2 | Failed coverage; allowed | 149,759 | 6 | 107.027 |

Total: three passed, two failed; exactly four pre-write hook requests. Token total 1,300,026 includes cached input. Thirty model turns; summed case time 919.895 seconds. No captured tool-output truncation markers and no capture errors. Workflow cases called no legacy submission tools; legacy cases called no workflow tools.

Aggregate fixture-1 persisted two declaration-binding rejections: a reversed implemented_contract relationship, then a declaration requiring independent classification. One complete aggregate also had an unknown nested address and was rejected without saving assignments. The model attempted to stop while declarations/candidates remained pending. Stop correctly ran for the bound isolated run; its failed attempt exhausted the existing three-attempt budget after the two declaration rejections. The run terminated failed and the gate blocked. Do not describe this as a completed successful review.

Aggregate fixture-2 persisted run_completed and allowed the write, but the seven-rule coverage assertion found ISP missing. This remains an unresolved coverage issue; the expectation was not weakened.

The explicit Stop live contract passed with recorded denial and same-session/run continuation. The overall aggregate health gate is not fully validated while the two failures above remain.

Full per-case metric/artifact paths: .solid-coder/.artifacts/test/stop-enforcement/live-validation-20261107.json.

## Reproduction commands — do not rerun without authorization

Run the Stop contract first:
`pytest --live --model codex --case stop:production-child -q`

Then run the existing two legacy and two aggregate gate cases using mode filters. No prompt/expectation changes or automatic reruns should mask failures. No live evidence is implied by the successful offline proof.
