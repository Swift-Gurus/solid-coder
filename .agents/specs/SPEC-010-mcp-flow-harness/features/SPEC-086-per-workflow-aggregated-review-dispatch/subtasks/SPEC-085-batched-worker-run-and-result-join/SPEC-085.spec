---
number: SPEC-085
feature: batched-worker-run-and-result-join
type: subtask
status: ready
parent: SPEC-086
blocked-by: [SPEC-083, SPEC-084]
blocking: []
---

# Batched Worker Run and Result Join

## Description

Defines how a worker runs one batched assignment and how the parent joins the results. The worker starts with `flow_start`, gets one aggregate prompt covering every item, and finishes a single-phase workflow with exactly one valid `flow_next`. The parent joins per-instance results, including those from split assignments of the same workflow, into the same shape as an inline aggregate run. It reuses the SPEC-080 lifecycle and join; only the child prompt content and the merging of split assignments change. Terms follow the SPEC-086 glossary.

## Input / Output

| | Detail |
|---|---|
| Input | Assignments from SPEC-084, with their item content; rule workflows from SPEC-083. |
| Output | Per child: a run log under `<parent-run-dir>/logs/delegate/<id>/`. In the parent: per-instance results (instance ID, item, outputs, scores) in `workflows.<alias>.results`, in prepared order, with split assignments of a workflow merged into one result set. Consumed by rule scoring, reports, `solid-review`, `solid-gate-on-write` and the `code-review` skill. |

## User Stories

### US-1: Run a batched assignment and join its results

As the system, when a worker runs an assignment, every item is answered in one aggregate turn per model phase, and the parent publishes per-instance results identical to an inline aggregate run.

**Acceptance Criteria:**

- **AC1** The worker's first flow call is `flow_start` with its delegation ID. The first prompt contains every item's identity and source exactly once.
- **AC2** A workflow with one model phase completes after exactly one valid `flow_next`. A workflow with more model phases returns each later prompt to the same worker through the same child run.
- **AC3** If a submission is rejected for some instances, the response lists each rejected instance ID with its reason. Instances accepted from that submission stay closed and are not requested again. This uses the existing aggregate per-instance acceptance inside the child run.
- **AC4** For the same input, the parent's joined results (instance IDs, items, outputs and scores) equal the inline aggregate bundle's results, whatever order children finish in.
- **AC5** When a workflow was split into several assignments, the parent publishes one result set for that workflow, in prepared item order.
- **AC6** A child that exhausts its attempt budget fails only its own assignment. Other assignments, including other slices of the same workflow, keep their published results. The parent reports the failed assignment after the remaining children settle, as SPEC-080 AC12 defines.
- **AC7** When an assignment is retried after a lost worker, timeout or rejection, the new attempt carries only the items not yet accepted. Accepted items keep their results and are not re-sent.

## Technical Requirements

- Extend the linked review prompt augmentation so that it renders the source of every item in the assignment, not just one unit.
- Reuse the SPEC-080 delegation lifecycle, attempt policy and result reader unchanged. Add only the merging of split assignments of one workflow into a single ordered result set.
- Per-instance acceptance and rejection reuse the existing aggregate mechanisms (SPEC-045, SPEC-067). Do not add a new state owner.
- Follow the repository coding rules: TDD (red, green, refactor, then a mutation check), no default-constructed dependencies, protocols with at most 2-3 methods and one cohesion group, decorators for extending behaviour.

## Connects To

| Direction | Spec / module | Relationship |
|---|---|---|
| Upstream | SPEC-084 | Assignments and item content. |
| Upstream | SPEC-083 | Single-turn rule workflows. |
| Integration | SPEC-080 | Lifecycle, attempts, logs and join. |
| Integration | SPEC-045, SPEC-067 | Aggregate phase compilation and per-instance acceptance. |
| Downstream | Rule scoring, reports, `solid-review`, `solid-gate-on-write`, `code-review` skill | Consume joined results. |

## Diagrams

```mermaid
flowchart LR
    A[SPEC-084 assignment] --> W[Worker]
    W --> E[Flow engine child run]
    E --> J[Join: merge slices, order by prepared order]
    J --> R["workflows.alias.results"]
```

```mermaid
sequenceDiagram
    participant W as Worker
    participant E as Flow engine
    participant P as Parent run
    W->>E: flow_start(flow, delegation_id)
    E-->>W: run_id + one aggregate prompt (all items)
    W->>E: flow_next(all answers)
    alt all valid, single phase
        E-->>W: complete
    else some rejected
        E-->>W: rejected instance IDs + reasons
        W->>E: flow_next(corrected instances)
    else next model phase
        E-->>W: next aggregate prompt
    end
    E->>P: publish validated per-instance results
    P->>P: merge slices of the same workflow
```

## Test Plan

### Unit Tests — Child prompt
- When a child receives 5 items, the first aggregate prompt contains each item's identity and source exactly once.

### Unit Tests — Submission handling
- When a submission rejects 1 of 5 instances, the response names that instance and its reason, and the 4 accepted instances are not requested again.

### Unit Tests — Join
- When children complete in reverse order, the joined results equal the inline aggregate bundle's results for the same input.
- When a workflow is split into 3 assignments, the parent publishes one result set in prepared order.
- When a worker is lost after 3 of 5 items were accepted, the retry attempt carries only the 2 unaccepted items and the 3 accepted results are unchanged.
- When one slice exhausts its attempts, the other slices and workflows keep their results, and the parent reports the failed slice after the rest settle.

### Live e2e — Codex and Claude
- When a folder with several eligible units and a repo-defined rule is reviewed, preparation runs once per file, one child run starts per eligible workflow, and each single-phase worker's flow calls are exactly `flow_start` followed by one `flow_next`.
- When a git diff is reviewed, unit-scoped workflows receive only units overlapping changed ranges, and file-scoped workflows receive each changed file whole.
- When a multi-phase repo rule is included, its worker receives each later prompt in the same worker, and its results reach the same join.

## Definition of Done

- [ ] The live e2e evidence identifies the parent and each child run for both backends.
- [ ] `mise run lint:check` and `mise run test` pass.
