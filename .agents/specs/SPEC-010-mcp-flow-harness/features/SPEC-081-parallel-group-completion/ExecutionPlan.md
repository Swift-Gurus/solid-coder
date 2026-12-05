# SPEC-081 execution plan

[Parallel group completion spec](SPEC-081.spec)

## 1. Verify the transport and reproduce the barrier failure

- Use the existing detached-session and native-subagent fixtures to hold two children open. Give the parent an independent model step and an independent engine step. Run both through the production MCP entry points and capture the prematurely released work and current waiting response.
- Probe a held parent request through the configured MCP host. Verify that child calls, Stop, cancellation and a client reconnect can progress during the wait. Probe the native host completion path under a two-slot limit with three assignments. Confirm what the host returns at its deadline and whether resumption can happen without a model turn. Use these results to choose the wait mechanism.

**Exit check.** The red regressions exercise the current behavior, and the selected transport path can wait beyond ordinary worker completion times without waking the model on unchanged state.

## 2. Enforce the parallel group boundary

- Preserve group identity through include resolution and replay. Use it at readiness and automatic-step execution so an active group can advance its own work while later outside steps stay withheld. Use the normal dependency frontier to reach the group, including when the bundled review uses a single parallel include.
- Verify empty and skipped groups, mixed worker modes, ordered publication, failure after sibling settlement, and nested ownership. Update the older SPEC-080 assertions that expect independent parent work to run during an active parallel group.

**Exit check.** Each ready child starts at the configured capacity and outside parent work is withheld until settlement. Existing findings, scoring, scoped inputs and child execution policies pass their respective checks.

## 3. Move completion waiting out of the model

- Reuse the existing session supervisor and persisted delegation outcomes. Let a parent advance wait for actionable state, without holding locks or productive session slots needed to complete descendants.
- In native mode, reuse the host's completion wait and offer handling. Use a completion to drive collection or to offer the next queued worker. Reconcile current attempt identity before publishing results.
- Test partial completion, duplicate notifications, cancellation, timeout and restart. Update production tool instructions, live prompts and the YAML reference to describe the same wait behavior.

**Exit check.** The recorded parent can emit work submissions, actionable launches and completion-driven collection. The held-worker tests show zero model requests while the wait state is unchanged.

## 4. Rerun and compare the four live cases

Use the existing Codex profile and the two original fixtures. The existing cases select the same workflow and expectations and switch the worker mode through fixture TOML.

```sh
mise exec -- python -m pytest --live --protocol --model codex -k 'gate:parallel' -q -s --tb=short
```

Keep the before-and-after limits matched within each mode. The saved session runs used four slots and the saved native runs used two. The table records the captured baseline for the same two fixtures. The separate fresh-context native fixture-2 run used 823,738 tokens in 113.20 seconds and can help attribute the effect of history. For a matched native fixture-1 control with fresh context, rerun the pre-barrier implementation with the verified no-fork launch change if the comparison needs to isolate those two changes.

| Fixture | Worker | Baseline seconds | Baseline total tokens | Baseline parent tokens | Baseline worker tokens |
| --- | --- | ---: | ---: | ---: | ---: |
| 1 | Session | 230.28 | 3,165,247 | 1,255,662 | 1,909,585 |
| 2 | Session | 52.35 | 554,157 | 235,143 | 319,014 |
| 1 | Subagent with inherited context | 472.60 | 5,017,542 | 1,223,509 | 3,794,033 |
| 2 | Subagent with inherited context | 108.03 | 850,348 | 433,651 | 416,697 |

Report parent polls and timer calls separately from child model work. The session parent had 45 polls and 44 timer calls on fixture 1 and 11 polls and 10 timer calls on fixture 2. In fixture 1, the CatalogService DRY worker selected one candidate for inspection in the session run and 13 in the native run. Preserve those workload counts in the comparison to avoid attributing every token or time difference to waiting.

**Exit check.** The two fixture outcomes hold in both modes, the first child response still contains its assigned source, and the traces show zero parent polling or timer calls. The report records all four results and the measured parent-token deltas. Run the repository lint and full test tasks on the final implementation.

Saved evidence is in the repository's ignored artifact directory. [Live comparison](../../../../../.solid-coder/.artifacts/test/review-mode-comparison/2026-12-03/results.md) · [Polling and fresh-context analysis](../../../../../.solid-coder/.artifacts/test/review-mode-comparison/2026-12-03/session-poll-analysis.md)

## Measured runs

All four live cases passed with zero parent progress polls and zero timer calls. The two session runs used one pending parent advance each. The native runs used 13 and five completion-driven advances and launched every native worker with `fork_turns: "none"`. The trace showed the assigned source exactly once in every worker's first response. [SPEC-081 live comparison](../../../../../.solid-coder/.artifacts/test/review-mode-comparison/2026-12-03/spec-081-live-comparison.md)
