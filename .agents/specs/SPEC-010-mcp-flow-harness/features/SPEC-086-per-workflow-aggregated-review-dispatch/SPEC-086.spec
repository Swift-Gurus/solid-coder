---
number: SPEC-086
feature: per-workflow-aggregated-review-dispatch
type: feature
status: ready
parent: SPEC-010
blocked-by: [SPEC-041, SPEC-067, SPEC-071, SPEC-042]
blocking: []
---

# Per-Workflow Aggregated Review Dispatch

## Description

A developer prepares code once (one file, a folder or a git diff via SPEC-041) and reviews it with every eligible review workflow. Each eligible workflow runs in one isolated worker, or several when its items exceed the batch limit. The worker receives all of its eligible items at once and answers them in one aggregated model turn. Default execution, presentation and dispatch modes come from `.solid-coder/config.toml`, so switching the whole review to aggregated parallel mode needs no YAML edits. This index extends SPEC-045 aggregate phases, SPEC-067 policy inheritance and SPEC-080 parallel delegation. It does not add another batching engine.

## Glossary

| Term | Meaning |
|---|---|
| Unit | One reviewable declaration produced by SPEC-041 preparation, with identity, source, analysis and changed ranges. |
| Item | One element of a batch. For a unit-scoped workflow an item is a unit. For a file-scoped workflow (`rule.scope: file`) an item is one whole prepared file. |
| Instance | The engine's per-item execution identity inside a child run. Results are keyed by instance. |
| Assignment | One delegated child: workflow ID, delegation ID, and an ordered list of items within the estimated `max_batch_tokens` budget (and the optional `max_batch_items` cap), each carrying identity, source, analysis and changed ranges. |
| Enrolled workflow | A catalog workflow whose rule declaration has `auto_include` enabled. |
| Eligible item | An item that passes the workflow's rule matching (unit kinds, file extensions, tags) and the project policy decision. A file with zero eligible units adds nothing to that workflow. |
| Worker capability | Subagent mode when the current host supports subagents; session mode when `[flow_engine].parallel_delegate = session` with a configured session backend. |

## Input / Output

| | Detail |
|---|---|
| Input | SPEC-041 normalized review input (ordered files, units, source, analysis, changed ranges); workflow YAML policy (`execution`, `presentation`, `for_each.mode`, dispatch) at include site or workflow root; `[flow_engine.defaults]`, `[flow_engine].max_batch_tokens`, `chars_per_token` and the optional `max_batch_items` from `.solid-coder/config.toml` through SPEC-071 layering. |
| Output | One isolated child run per assignment, logged under `<parent-run-dir>/logs/delegate/<id>/` as in SPEC-080. The parent receives joined per-instance results through `workflows.<alias>.results`; rule scoring, `solid-review`, `solid-gate-on-write` and the `code-review` skill consume them for the lifetime of the parent run. The run snapshot records the effective policy and its origin per scope. |

## Subtasks

| # | Spec | Scope | Blocked by |
|---|---|---|---|
| 1 | SPEC-082 policy-defaults-and-dispatch-axis | `[flow_engine.defaults]`, an independent dispatch axis, precedence, origins in snapshots | — |
| 2 | SPEC-083 single-turn-rule-exceptions | Fold exception judgement into first-turn classification for SRP, ISP and Structured Concurrency | — |
| 3 | SPEC-084 batched-workflow-assignment-planning | One assignment per workflow (split at `max_batch_tokens` or the optional `max_batch_items`), item content, the `solid-review-parallel-aggregate` bundle | SPEC-082 |
| 4 | SPEC-085 batched-worker-run-and-result-join | Worker turn contract, partial rejection, joining split assignments, end-to-end acceptance | SPEC-083, SPEC-084 |

## Connects To

| Direction | Spec / module | Relationship |
|---|---|---|
| Upstream | SPEC-041 | Supplies prepared files, units, source, analysis and changed ranges for a file, folder or git diff. |
| Upstream | SPEC-035, SPEC-037 | Workflow catalog, include expansion, rule matching and selection. |
| Upstream | SPEC-067 | Policy inheritance and explicit-versus-omitted semantics, extended with a config layer and a dispatch axis. |
| Upstream | SPEC-071 | Layered config lookup that supplies `[flow_engine.defaults]`. |
| Integration | SPEC-080 | Delegation lifecycle, `flow_start` assignment, attempt policy, logs and result join. Reused unchanged; only assignment cardinality and child input content change. |
| Integration | SPEC-045, SPEC-042 | Aggregate phase compilation, per-instance acceptance and batched `for_each` presentation inside each child. |
| Downstream | Rule scoring, `workflows.<alias>.results` | Consume joined per-instance results. |
| Downstream | `solid-review`, `solid-gate-on-write`, `code-review` skill | Gain batched parallel review through the new bundle or the config defaults. |

## Diagrams

```mermaid
flowchart LR
    Cfg[".solid-coder/config.toml<br/>[flow_engine.defaults]"] --> Policy[SPEC-082 policy resolution]
    YAML[Workflow YAML policy] --> Policy
    Prep[SPEC-041 prepared input] --> Plan[SPEC-084 assignment planning]
    Catalog[Catalog + rule matching + project policy] --> Plan
    Policy --> Plan
    Rules[SPEC-083 single-turn rules] --> Run
    Plan --> Run[SPEC-085 worker runs]
    Run --> Join[Result join<br/>workflows.alias.results]
    Join --> Scoring[Scoring and reports]
```

```mermaid
flowchart TD
    A[file / folder / git diff] --> B[Prepare once per file]
    B --> C[Resolve enrolled workflows and eligible items]
    C --> D{for_each mode under parallel dispatch}
    D -- batch --> E[Assignments per workflow<br/>within max_batch_tokens each]
    D -- individual --> F[One assignment per item<br/>SPEC-080 behaviour]
    E --> G[Worker: flow_start]
    G --> H[One aggregate prompt for all items]
    H --> I[flow_next with all answers]
    I --> J{More model phases?}
    J -- no --> K[Child complete]
    J -- yes --> H
    K --> L[Join per-instance results in parent]
```

```mermaid
sequenceDiagram
    participant P as Parent driver
    participant E as Flow engine
    participant W as Worker (per assignment)
    P->>E: flow_start solid-review-parallel-aggregate
    E->>E: Prepare once per file, resolve policy, plan assignments
    E-->>P: One launch instruction per assignment
    P->>W: Spawn with flow_start(flow, delegation_id)
    W->>E: flow_start
    E-->>W: child run_id + one aggregate prompt for all items
    W->>E: flow_next(run_id, answers for all instances)
    alt valid and single-phase
        E-->>W: complete
    else some instances rejected
        E-->>W: rejected instances with reasons
        W->>E: flow_next(corrected instances only)
    end
    E->>E: Join per-instance results
    P->>E: flow_next (poll)
    E-->>P: Scoring / terminal result
```

## Definition of Done

- [ ] SPEC-082, SPEC-083, SPEC-084 and SPEC-085 have `status: done`.
- [ ] `.claude/docs/workflow-yaml-reference.md` documents the dispatch axis, the precedence order, batched delegation, token-budget splitting (`max_batch_tokens`, `chars_per_token`, optional `max_batch_items`) and `[flow_engine.defaults]`.
- [ ] `.solid-coder/config.toml` contains a commented `[flow_engine.defaults]` example, `max_batch_tokens`, `chars_per_token` and a commented optional `max_batch_items`.
