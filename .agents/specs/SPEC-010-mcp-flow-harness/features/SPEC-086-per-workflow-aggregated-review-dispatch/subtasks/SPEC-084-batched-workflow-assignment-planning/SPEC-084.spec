---
number: SPEC-084
feature: batched-workflow-assignment-planning
type: subtask
status: ready
parent: SPEC-086
blocked-by: [SPEC-082, SPEC-041, SPEC-042]
blocking: [SPEC-085]
---

# Batched Workflow Assignment Planning

## Description

Plans delegated work as one assignment per eligible workflow instead of one per (workflow × unit). An assignment is split only when a workflow's items exceed the estimated `max_batch_tokens` budget or the optional `max_batch_items` cap. Each assignment carries the complete content of its items, so the worker never reads files. This subtask also adds the `solid-review-parallel-aggregate` bundle, which composes SPEC-041 preparation with batched parallel dispatch. Terms follow the SPEC-086 glossary.

## Input / Output

| | Detail |
|---|---|
| Input | SPEC-041 prepared input; the enrolled workflows and eligible items from the existing catalog, rule matching and project policy; the effective dispatch and `for_each` mode from SPEC-082; `[flow_engine].max_batch_tokens` (default 15000), `[flow_engine].chars_per_token` (default 4) and `[flow_engine].max_batch_items` (optional, no default). |
| Output | An ordered list of assignments (workflow ID, delegation ID, ordered items with identity, source, analysis and changed ranges), handed to the SPEC-080 delegation lifecycle. Each assignment's items become the child run's batched `for_each` collection. |

## User Stories

### US-1: Plan one assignment per eligible workflow

As the system, when a parallel-dispatched include with batch `for_each` runs over prepared input, it produces the minimum number of assignments per workflow, each carrying its eligible items with complete content.

**Acceptance Criteria:**

- **AC1** With `dispatch: parallel` and `for_each.mode: batch`, from YAML or from `[flow_engine.defaults]`, each eligible workflow's eligible items are split into consecutive slices in prepared order. A slice closes when adding the next item would exceed `max_batch_tokens`, or `max_batch_items` when that cap is set, whichever is reached first.
- **AC2** With `for_each.mode: individual`, assignments are produced one per item, matching SPEC-080.
- **AC3** For R enrolled workflows with at least one eligible item whose items each fit one slice, exactly R assignments are produced. A workflow with zero eligible items produces no assignment.
- **AC4** For a unit-scoped workflow, items are its eligible units. For a file-scoped workflow (`rule.scope: file`), items are its eligible files, each with whole-file content.
- **AC5** For a git-diff input, unit-scoped workflows receive only units that overlap changed ranges, and file-scoped workflows receive every changed file whole.
- **AC6** Every item in an assignment carries identity, source, analysis and changed ranges. The child's first prompt can be rendered from the assignment alone.
- **AC7** Preparation runs once per file in the parent. Child runs perform no preparation step.
- **AC8** `[flow_engine].max_batch_tokens` accepts an integer ≥ 1 and defaults to 15000. `[flow_engine].max_batch_items` accepts an integer ≥ 1 and has no default (no item cap). `[flow_engine].chars_per_token` accepts a positive number and defaults to 4. Any other value fails configuration loading, naming the key and file.
- **AC9** The `solid-review-parallel-aggregate` bundle runs SPEC-041 preparation, then includes all enrolled rules with `for_each.mode: batch` and parallel dispatch. Existing bundles keep their behaviour unless `[flow_engine.defaults]` changes their omitted settings.
- **AC10** An item's token estimate is the Unicode character length of its content (identity, source, analysis and changed ranges) serialized as canonical JSON with sorted keys and no whitespace, divided by `chars_per_token`. The estimate uses no tokenizer or model call.
- **AC11** An item whose estimate alone exceeds `max_batch_tokens` gets its own assignment. The parent event log records an oversize warning with the item identity, its estimate and the limit.

## Technical Requirements

- Current behaviour, for context: a parallel include creates one child per (workflow × unit), each child receives exactly one unit, and the child prompt renders one unit's source. All three change here; the first two in planning, the third through the item content that SPEC-085 renders.
- Extend the existing delegation invocation planning. Do not add a parallel planner. Under batch mode, one invocation per workflow slice carries the slice as its bound collection.
- The file-scoped adapter currently drops the per-unit loop and binds a single file. Under batch mode it must produce a collection of eligible files instead.
- Eligibility reuses the existing enrolled-rule selector, rule applicability evaluation and project policy decision unchanged.
- Delegated workers must receive the flow-engine `flow_start` and `flow_next` tools in both Claude subagent and Codex session modes.
- Follow the repository coding rules: TDD (red, green, refactor, then a mutation check), no default-constructed dependencies, protocols with at most 2-3 methods and one cohesion group, builders/factories for complex construction.

## Connects To

| Direction | Spec / module | Relationship |
|---|---|---|
| Upstream | SPEC-041 | Prepared files, units and changed ranges. |
| Upstream | SPEC-082 | Effective dispatch and `for_each` mode. |
| Upstream | Catalog, rule matching, project policy (SPEC-035, SPEC-037, SPEC-039) | Enrolled workflows and eligible items. |
| Integration | SPEC-080 | Admits, launches and tracks each assignment. |
| Downstream | SPEC-085 | Runs each assignment and joins results. |

## Diagrams

```mermaid
flowchart LR
    Prep[SPEC-041 prepared input] --> Elig[Eligibility per workflow]
    Cat[Catalog + matching + policy] --> Elig
    Pol[SPEC-082 policy] --> Plan[Assignment planner]
    Elig --> Plan
    Lim["max_batch_tokens / optional max_batch_items"] --> Plan
    Plan --> Deleg[SPEC-080 delegation]
```

```mermaid
flowchart TD
    A[Workflow W, N eligible items] --> B{for_each mode}
    B -- individual --> C[N assignments]
    B -- batch --> D{N == 0?}
    D -- yes --> E[No assignment]
    D -- no --> F["consecutive slices in prepared order<br/>close at max_batch_tokens or max_batch_items cap"]
    F --> G{Scope}
    G -- unit --> H[Items = eligible units]
    G -- file --> I[Items = eligible whole files]
```

## Test Plan

### Unit Tests — Assignment planning
- When 3 units and 2 eligible workflows are planned with batch mode under parallel dispatch, 2 assignments are produced, each carrying only its workflow's eligible units.
- When a workflow has 0 eligible items, no assignment is produced for it.
- When `for_each` is individual under parallel dispatch, one assignment is produced per item.
- When a workflow has 120 small eligible items, `max_batch_tokens` is unset (default 15000) and `max_batch_items = 50`, 3 assignments of 50, 50 and 20 items are produced in prepared order.
- When `max_batch_items` is unset and all items fit 15000 estimated tokens, one assignment per workflow is produced.
- When `max_batch_tokens = 1000`, `chars_per_token` is unset and 3 items serialize to 1600, 1600 and 2000 characters, 2 assignments [a, b] and [c] are produced.
- When both limits are set, a slice closes at whichever limit is reached first.
- When one item's estimate alone exceeds `max_batch_tokens`, it gets its own assignment and an oversize warning names it, its estimate and the limit.
- When the same items and configuration are planned twice, assignment boundaries and delegation IDs are identical.
- When a file-scoped workflow is planned over 3 files, 1 assignment is produced with 3 file items, each holding whole-file content.
- When a git diff is the input, a unit-scoped workflow receives only units overlapping changed ranges, and a file-scoped workflow receives each changed file whole.

### Unit Tests — Item content and config
- When an assignment is built, every item carries identity, source, analysis and changed ranges.
- When `max_batch_tokens = 0`, `max_batch_tokens = 1.5`, `max_batch_items = 0` or `chars_per_token = 0`, configuration loading fails, naming the key and the file.
- When no limits are configured, planning uses a 15000-token budget and no item cap.

### Integration Tests — Bundle
- When `solid-review-parallel-aggregate` runs over a folder, preparation runs once per file in the parent and no child run contains a preparation step.

## Definition of Done

- [ ] The `solid-review-parallel-aggregate` bundle is documented in the workflow YAML reference.
- [ ] `mise run lint:check` and `mise run test` pass.
