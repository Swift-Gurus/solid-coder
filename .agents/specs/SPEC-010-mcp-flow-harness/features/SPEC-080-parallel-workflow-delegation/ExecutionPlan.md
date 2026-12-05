# SPEC-080 execution plan

The [structured implementation plan](implementation-plan.json) carries every acceptance criterion, test case, and Definition of Done item from the [spec](SPEC-080.spec). One child run owns one resolved invocation of any discovered workflow. The parent prepares inputs once, can advance independent work, and joins accepted outputs in the include’s original order.

## Verified production boundaries

| Responsibility | Repository entry points | Change |
| --- | --- | --- |
| Discovery and include expansion | `mcp-server/harness/workflow/package_workflow_source_discoverer.py`, `mcp-server/harness/include/include_alias_group_entry_parser.py`, `mcp-server/harness/include/workflow_include_policy_resolver.py`, `mcp-server/harness/include/recursive_dynamic_include_group_materializer.py`, `mcp-server/harness/include/included_workflow_steps_resolver.py` | Share the existing selection, condition, iteration, input binding and source identity before the resolver expands individual child steps. Preserve linked include boundaries through assembly and workflow snapshot reload. Scope, exclusions, and unit/file selectors remain governed by the existing catalog. |
| MCP transport and configuration | `mcp-server/flow_engine/server.py` → `application_factory.py` → `flow_tool_registration.py`, `mcp-server/pipeline/flow_run_creator.py`, `mcp-server/pipeline/flow_tool_callables_factory.py`, `mcp-server/health/config/flow_engine_config.py` | Extend the existing tools and production factory. The same server handles ordinary starts, linked isolated starts and output-free advances. Exercise nested and flat response renderers. |
| Run ownership, replay and Stop | `mcp-server/harness/flow/flow_initializer.py`, `mcp-server/harness/run/{run_provisioner,active_run_locator,event_appender,event_replayer,run_snapshot_resolver,run_completion_checker}.py`, `mcp-server/harness/flow/flow_status_reader.py`, `mcp-server/hooks/{flow_transition_gate_factory,stop_hook_dispatcher_factory}.py` | Link the normal isolated start and child files to the parent-owned directory. Resolve the same linked run in next, status and Stop. Include outstanding children before deciding readiness or writing any terminal result. |
| Outputs | `mcp-server/harness/workflow/{workflow_output_values_resolver,workflow_result_envelope_builder,workflow_results_context_builder}.py` | Preserve the current alias, original instance ID, item, declared outputs and owner visibility. Reuse the output projection and validation logic against authoritative child replay. The existing resolver currently uses included-instance context and parent-local steps. |
| Worker launch | `mcp-server/harness/session/session_delegate_runner.py`, `mcp-server/harness/batch/concurrent_session_delegate_batch_runner.py`, `mcp-server/harness/run/flow_run_orchestrator_factory.py`, `mcp-server/health/config/mcp_config_builder.py`, `mcp-server/health/{claude_runner_strategy,codex_runner_strategy}.py` | Reuse backend and strict MCP configuration seams. The legacy batch waits for worker results in the requesting process. Linked session dispatch needs its own durable supervisor. Verify native subagent permissions in the configured driver and in launched coordinators. |

## 1. Preserve each resolved invocation

Start with the six include/binding unit cases and the explicit-selector and default-mode MCP cases in the structured plan. Add the parallel execution mode and optional include selector, following existing parser and policy seams. An explicit selector delegates even outside a parallel group. An omitted selector in a parallel group inherits `[flow_engine].parallel_delegate`, whose default is `session`. Ordinary workflow discovery supplies the ID and the child starts at its normal entry point. Carry canonical workflow identity, owner/include coordinates, source index, input values and result scope forward before flattening. Use the existing rule catalog as another source of invocations. Keep granularity and aggregate policy distinct from delegation, and keep batch presentation independent of cardinality. Preserve the legacy standalone step fields `type: delegate`, `mode: session` or `mode: subagent`, and `prompt`.

**Exit check.** One direct include yields one assignment. Two workflows over two eligible items yield four distinct workflow/item pairs. Skips and empty expansions admit zero workers and release the applicable dependency. Short and batch syntax select the same instance IDs. Preparation inputs retain the exact object, string and array types, and configuration precedence passes. Run the changed parser/materializer suites alongside `tests/mcp-server/harness/test_dynamic_workflow_include_loading.py` and `tests/mcp-server/harness/include/`.

## 2. Admit and reopen one linked child

Start with an actual JSON-RPC project subprocess that exits after admission, followed by separate processes attempting the same start concurrently. Add wrong-workflow, wrong-parent and wrong-project cases. Record the immutable inputs, intended child run identity and admission before exposing the launch call. Use a project-local lookup to route linked IDs to the immediate owner’s `logs/delegate/<id>/`. Preserve the first attempt’s ordinary run files directly in that directory and retain later attempts under distinct subdirectories. Each linked `flow_start` call carries `flow`, `isolated: true`, and the opaque `delegation_id`. Use the first issued ID as the stable assignment and log directory ID. Reoffer the same ID during an active attempt so redelivery returns one child run. Each retry issues a fresh `delegation_id` that maps to the same assignment and log directory. A delayed start carrying a closed attempt’s ID leaves the current attempt unchanged. Keep the existing `runs/subagents/<run-id>` lookup for unlinked runs.

Serialize replay, compare-and-transition, admission and publication with process-independent locks. Design one recoverable source of truth and rebuild any derived lookup or audit projection after failure. Make claim and provisioning recoverable after reservation but before the workflow snapshot, metadata or start event is complete. Resolve the actual run location from the validated project-local index. Do not hold the owner lock while executing the child, reading an independently mutable child state under its lock, or waiting on a backend.

**Exit check.** Redelivering one active start resolves one run with the original values even after process exit. Conflicting claims leave it available to its owner. Equal display labels lead to different delegate directories. The child renders prepared data and the parent has one preparation event. Run the new transport tests with `tests/mcp-server/harness/test_isolated_run_session_handoff.py` and `tests/mcp-server/flow_engine/`.

## 3. Join, retry and enforce Stop

Start with held-worker tests using a controlled launcher. Reconcile settled children in `flow_start` and `flow_next` before readiness and terminal checks can release their consumers. Return ordinary parent steps alongside subagent calls where applicable. When only children are outstanding, use the waiting response with its positive retry interval and accurate count. Polls without parent output leave turns and attempts unchanged. Apply this barrier to automated execution, submission short circuits and production Stop, including the existing isolated transcript-failure recovery path when the run still owns children.

Validate only the current attempt’s authoritative terminal child result. Resolve the normal child’s root output declarations against its replayed state and publish one accepted event per assignment. Derive `workflows.<alias>.results` from the accepted records in source order and in the existing scope. A queued or launched assignment can fail visibly even if it never claims a child run. Retry, timeout and rejected output affect only their invocation. Close admission on the parent deadline or cancellation, then record the settlement of outstanding work before final release. Use injected deadlines and the persisted owner transition for this lifecycle. Existing step attempts and `max_turns` remain separate from elapsed-time waits.

**Exit check.** Independent work completes at a barrier, consumers wait for all required results, and Stop blocks with or without a consumer. A success report before terminal child completion has no effect. Reverse completion preserves the inline control’s ordered, typed result envelopes. Restart around child completion and parent publication leaves one accepted event and one result. An exhausted required child reports failure only after active siblings settle. Repeat with invalid output, lost worker, cancellation, deadline, and a fenced late result. Run the focused MCP suite and `tests/integration-tests/hooks/stop/` with live files excluded.

## 4. Run sessions beyond the requesting process

Start with a three-worker production transport test at a cap of two, and close the MCP process holding the initial client connection after dispatch. Use a separately started supervisor with detached stdio and a project-scoped ownership lock. Wake it after committing admissions and on recovery. It claims work under a durable lease, launches the configured backend with the issued call and immutable project identity, and replenishes capacity when a slot opens without relying on another parent request. Record the attempt generation and launch identity before the external handoff. Reconcile recorded leases and child state on supervisor restart before replacing workers. Use the issued `delegation_id` to fence ambiguous handoffs and use liveness, claim and settlement evidence to recover from process loss.

Reuse the scoped flow configuration and backend factories. A worker must drive the actual flow MCP tools in the configured project. For a coordinator that is blocked on descendants, park its productive-session slot and reacquire capacity before it resumes productive work. Keep Stop active and the immediate ancestry recorded while parked. Verify that the supervisor’s worker/receipt lifecycle and the host’s native behavior can implement this distinction at the one-slot limit.

**Exit check.** The parent request returns before held workers complete. At most two executable session assignments overlap and a third starts automatically after release. Closing the client process does not interrupt work. Supervisor restart does not duplicate a valid claim or result. Active-child ownership prevents premature Stop across process boundaries. Run the focused session-limit cases and the new process/recovery cases, plus `tests/mcp-server/harness/test_session_delegate_capabilities_integration.py`.

## 5. Dispatch subagents and verify the nested driver

Start with the two-assignment subagent contract and nested case. For each dispatchable invocation the current driver receives a distinct isolated `flow_start` instruction. Each subagent calls `flow_start` for its assigned workflow, then calls `flow_next` with its child run ID after each step until the workflow finishes. With two ready invocations and two available slots, the second can start while the first is still running.

Expose launch capacity through the host adapter and use real launch permissions and exact flow tools. Bind offers to attempts so a repeated response can safely reoffer an unacknowledged launch. Scope child capabilities to the configured backend, flow tools and authorized native agent launch for coordinators. Record unavailable capability as a failure for the affected invocation. A delegated session that receives subagent instructions acts as their immediate owner, records the grandchildren under its own log directory, and stays active until they settle. Verify the delivery and failure-reporting mechanism at the actual host boundary; a registered in-process tool fixture alone does not establish native subagent support.

**Exit check.** Two worker starts precede either completion when capacity is available. Capacity shortages queue work, missing capability records a failed launch, and redelivery does not create a second run. Stop blocks for both waiting ancestors and the outer workflow continues its independent work. The nested case progresses with one session slot, uses explicit run IDs on every child advance, and exposes the final output after both joins. Run the focused suite, the production Stop transport tests and the configured-host cases below.

## 6. Verify the distributed contract

Start with deterministic parity between the parallel file-review package and the current inline rule execution. Add a parallel bundle next to [the aggregate bundle](../../../../../workflows/review/bundles/solid-file-review-aggregate/workflow.yaml), using [the spec example](resources/parallel-file-review.yaml) and canonical rule workflows. Check source identities, skipped rules, empty unit input, duplicate labels, file-scoped rules, typed envelopes, observations and scores. Document ordinary project packages, selector precedence, iteration and batch behavior, nesting, wait and logs in the [YAML reference](../../../../../.claude/docs/workflow-yaml-reference.md). Link the distributed bundle. Verify packaged discovery and runtime dependencies using the repository’s installation smoke check.

**Exit check.** A newly authored project workflow delegates through either mode without registration changes. The automated suite, legacy compatibility suites and documentation meet all four Definition of Done checks. Preserve live transcripts, correlated parent and child IDs, overlapping start evidence, per-step child run IDs, elapsed time, turn and token measurement, and original audit directories under the configured ignored artifact location. Report unavailable measurements explicitly.

## Verification

| Check | Result |
| --- | --- |
| Invocation planning | The phase-one parser, include, configuration, and compatibility command passed 137 tests and 16 subtests. The planner tests reload a serialized definition and compare exact invocation IDs, source order, and typed inputs. |
| Linked run and reconciliation | The production-process tests cover normal and isolated parent admission, concurrent claims after the original MCP process exits, invalid claims, recovery with a failed attempt, typed results, and ordered publication. |
| Session and native dispatch | The phase-four compatibility run passed 67 tests. Later acceptance adds explicit capability failure, bounded native slots, report feedback, text and flat rendering, and in-flight Stop for the configured nested run. |
| Final focused suites | 92 passed across delegation, parser and include handling, existing bundled reviews, the review artifact reader, and release-smoke tests. |
| Bundled parity | Five tests compare exact rule reports, observations, scores and provenance from the canonical inline and parallel bundles. The fixture supplies an unwritten prospective source with repeated labels and a file-scope rule. Empty input preserves the file-scope result. Missing, corrupt, or unreadable terminal artifacts retry only the affected rule. |
| Installed bundle | The copied-package tests and the Desktop-interpreter release smoke passed. The smoke discovers `solid-file-review-parallel` by ID, imports its detached supervisor, and drives a linked child from the installed MCP server through its join. |
| Root release | `mise run release:check` passed on December 3, 2026. The release lint task, all five non-live test groups and the installed-package smoke check completed in 313.82 seconds. |
| Formatting | Ruff checks and formatting passed for the changed Python and Markdown files, and `git diff --check` passed. Repository-wide `mise run lint:check` still reports formatting differences in 42 files. All 42 were present on the base and are outside this feature diff. |

The final focused command was:

```sh
mise exec -- python -m pytest tests/integration-tests/mcp/parallel_delegation tests/mcp-server/harness/include tests/mcp-server/harness/test_dynamic_workflow_include_loading.py tests/mcp-server/harness/test_solid_review_bundle_execution.py tests/mcp-server/hooks/test_flow_review_result_reader.py tests/scripts/test_release_smoke*.py --ignore-glob='*live.py' -q --tb=short
```

### Configured host

The configured Codex `gpt-5.6-terra` profile ran with shell, web search,
connectors and image generation disabled. Each worker could call the scoped
workflow server’s `flow_start` and `flow_next` and launch authorized native
descendants. The cases use synthetic workflow packages. Run each case from
the repository root with the following command. Substitute
`spec-080:subagent` or `spec-080:nested` for the other cases.

```sh
mise exec -- python -m pytest --live --protocol --model codex --case spec-080:session -q -s --tb=short
```

| Case | Result | Elapsed | Model turns | Tokens | Evidence |
| --- | --- | ---: | ---: | ---: | --- |
| Automatic sessions | Passed | 31.12 s | 15 | 160,219 | [Metrics](../../../../../.solid-coder/.artifacts/test/live-cases/09c56954baca450bb75b1e986f79b192/case-metrics.json) · [Host correlation](../../../../../.solid-coder/.artifacts/test/codex/e2e/parallel-workflow-delegation/session/20261203T054334Z-1c4714c9/host-correlation.json) |
| Native subagents | Passed | 32.50 s | 18 | 216,258 | [Metrics](../../../../../.solid-coder/.artifacts/test/live-cases/e199ab7e3a264d5aa1f14877faa61501/case-metrics.json) · [Host correlation](../../../../../.solid-coder/.artifacts/test/codex/e2e/parallel-workflow-delegation/subagent/20261203T054335Z-2dd4d0b5/host-correlation.json) |
| Session coordinator with native children | Passed | 49.32 s | 29 | 340,691 | [Metrics](../../../../../.solid-coder/.artifacts/test/live-cases/9a5aeb6acd154561999de1a86faced18/case-metrics.json) · [Host correlation](../../../../../.solid-coder/.artifacts/test/codex/e2e/parallel-workflow-delegation/nested/20261203T055121Z-9d52763d/host-correlation.json) · [Active Stop decisions](../../../../../.solid-coder/.artifacts/test/codex/e2e/parallel-workflow-delegation/nested/20261203T055121Z-9d52763d/active-stop.json) |

The three captures contain three, three, and four sessions, respectively. The
overlap check requires both child starts before either completion. The native
checks match actual spawn results to separate child threads, then verify each
child's successful `flow_start` and its two `flow_next` submissions under the
assigned run ID. Both ancestor Stop calls were blocked while a native
grandchild was active. The owner logs, snapshots and metadata are in the
saved `flow-run` directories. Each `session-artifacts.txt` points to the raw
capture used for the displayed measurements.

The initial scoped Codex attempts identified two launcher issues. The two
workflow tools required explicit per-tool approvals, and the bound Stop hook
needed the same synthetic state directory as the MCP subprocess. A short
configured probe passed after both fixes before the three cases were rerun.
[Probe metrics](../../../../../.solid-coder/.artifacts/test/live-cases/33998634a40c41d5aed15325d4446dab/case-metrics.json)

## Version 1.7.28 follow-up review

The review covered all 208 Python files in the original SPEC-080 change. Regression cases reproduced and then verified nested include ownership, admission at the model-turn limit, and Stop protection for an isolated run driven by an unbound session. Additional checks covered recovery after a supervisor exits between failure and retry, early flat retry, terminal driver retirement, and the ten-second worker registration deadline.

The journal now exposes narrow roles for admission, reads, attempts, publication, and worker selection. Production composition supplies each caller's role. The aggregate SOLID review first reported severe OCP, then severe DRY on an intermediate forwarding façade. The final typed bundle was compliant overall, including OCP, DRY, and LSP. Independent re-review confirmed the production and test-support findings were resolved. [Final journal result](../../../../../.solid-coder/.artifacts/review/spec-080-followup/journal-after/2fb4d7823d4d45f892112d2e7f6b4d17/results/review/result.json)

The final configured Codex run at `b4f8ae07` passed all three cases in 146.37 seconds. A test-only rendezvous proves that both workflows are running before either can finish. Native traces identify each worker and its own `flow_next` submissions.

| Mode | Elapsed | Model turns | Evidence |
| --- | ---: | ---: | --- |
| Sessions | 33.41 s | 14 | [Metrics](../../../../../.solid-coder/.artifacts/test/live-cases/637dbe3d391142529ebeb417554af9e6/case-metrics.json) |
| Subagents | 53.01 s | 21 | [Metrics](../../../../../.solid-coder/.artifacts/test/live-cases/ba146890ec65463d91de8401b9623fbe/case-metrics.json) |
| Session with nested subagents | 59.93 s | 30 | [Metrics](../../../../../.solid-coder/.artifacts/test/live-cases/f14a5cba29424288b42c854f1a0ba559/case-metrics.json) · [Stop decisions](../../../../../.solid-coder/.artifacts/test/codex/e2e/parallel-workflow-delegation/nested/20261203T165828Z-6ae8ec0b/active-stop.json) |

The Python shell-write guard was verified with raw `exec_command` and normalized `Bash` payloads through the packaged hook. The YAML loader was checked by running both the flow and block forms of `execution.mode` through production MCP. Both forms yielded the same two workflow offers and the same independent parent step.

The final `mise run release:check` passed in 324.09 seconds, including release lint, all five non-live test groups, and the installed-package check. Ruff lint and formatting passed for the changed paths. The separate repository-wide formatting check reported the same 42 baseline files, none in the release diff.

### Planning baseline

- The original delegation suite had 3 passing and 8 failing cases. The failures
  were at parallel-mode parsing or inline expansion.
- The planning root test reached an existing active-skill entry-point ledger
  failure after the first test group passed. Planning lint reported two
  import-order failures under `tests/evaluation/prepare/`.
