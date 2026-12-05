---
number: SPEC-083
feature: single-turn-rule-exceptions
type: subtask
status: ready
parent: SPEC-086
blocked-by: []
blocking: [SPEC-085]
---

# Single-Turn Rule Exceptions

## Description

SRP, ISP and Structured Concurrency each ask for their exception judgement in a separate model step after scoring, which forces a second model turn. This subtask moves that judgement into the first-turn classification, or into a fixed declaration where the answer is always false, so each rule finishes in one aggregate turn. It is a change to rule content only and keeps the reported outcomes the same. Terms follow the SPEC-086 glossary.

## Input / Output

| | Detail |
|---|---|
| Input | `workflows/review/rules/srp/workflow.yaml`, `isp/workflow.yaml`, `structured-concurrency/workflow.yaml`, and their existing fixtures. |
| Output | Updated rule workflows with no separate exception step, and `resources/baseline.json` in this spec folder holding the pre-change scores and findings for every SRP, ISP and Structured Concurrency fixture. Consumed by the SPEC-085 end-to-end tests and by every review that uses these rules. |

## User Stories

### US-1: Judge exceptions in the first model turn

As the system, when SRP, ISP or Structured Concurrency runs aggregated on prepared input, the exception judgement is part of the first model turn and scoring exempts excepted items.

**Acceptance Criteria:**

- **AC1** Before any rule edit, the current scores and findings of every SRP, ISP and Structured Concurrency fixture are recorded in `resources/baseline.json`.
- **AC2** Structured Concurrency reports `is_exception: false` for every unit without a model exception step.
- **AC3** SRP's first-turn classification reports, per unit, whether the facade/coordinator exception applies. SRP has no separate exception step.
- **AC4** ISP's first-turn member classification reports, per member, whether a member-level or whole-interface exception applies. ISP has no separate exception step.
- **AC5** An SRP unit reported as an exception is published as an exception, and its metrics are not reported as violations.
- **AC6** Excepted ISP members are excluded from the width, responsibility and stakeholder metrics. If every member of an interface is excepted, the interface is published as an exception.
- **AC7** In aggregate mode, Code Smells, SRP, ISP and Structured Concurrency each complete after exactly one valid model submission.
- **AC8** Every fixture's scores and findings equal `resources/baseline.json`. The only fixtures that change are those asserting the removed exception step, and each one is listed in this spec's execution plan.

## Technical Requirements

- Structured Concurrency: replace the exception step with a fixed rule-level exception declaration (`rule.exception: {is_exception: false}`), as Code Smells already does.
- SRP: add a unit-level `is_exception` boolean to the first-turn classification output schema. Its schema description states the conditions: every stored property and initializer parameter is protocol-typed; every method body purely delegates, with no business logic or branching on the unit's own mutable state; no collaborator is created internally. Remove `classify_exception`.
- ISP: extend the existing per-member `is_exception` schema description to include whole-interface exceptions: marker protocols, composition protocols of already-narrow protocols, framework-constrained `@objc` protocols, and test code, mocks, stubs, fakes and helpers. Remove `classify_exception`.
- Scoring filters on `is_exception` through the existing metric `when` and filter mechanism, as ISP's `not_excepted` filter does today. No engine change.
- Exception prompts that move into the classification schema keep their existing wording rules, such as "default implementations do not exempt additional exposed behaviour".

## Connects To

| Direction | Spec / module | Relationship |
|---|---|---|
| Upstream | SPEC-045 aggregate phases | Defines what counts as one model turn. |
| Downstream | SPEC-085 | Its end-to-end test expects one `flow_next` for these rules. |
| Downstream | Rule scoring, reports | Consume the exception outcome. |

## Diagrams

```mermaid
flowchart LR
    Prep[Engine preparation] --> Classify[First-turn classification<br/>with is_exception]
    Classify --> Metrics[Engine metrics<br/>exclude excepted items]
    Metrics --> Result[Exception or violation outcome]
```

```mermaid
flowchart TD
    A[Before: classify] --> B[metrics]
    B --> C[exception step = 2nd turn]
    D[After: classify + is_exception] --> E[metrics filter excepted]
    E --> F[done in 1 turn]
```

## Test Plan

### Unit Tests — Structured Concurrency
- When Structured Concurrency runs aggregated, it completes in 1 model turn and reports `is_exception: false`.

### Unit Tests — SRP
- When SRP classifies a pure protocol-typed coordinator, the first-turn output reports an exception and the unit is published as an exception rather than a violation.
- When SRP classifies a unit with business logic, it reports no exception and its metrics are scored as before.

### Unit Tests — ISP
- When one ISP member is excepted, that member is excluded from the width, responsibility and stakeholder metrics.
- When every member of a protocol is excepted, the interface is published as an exception.

### Integration Tests — Fixtures
- When SRP, ISP, Structured Concurrency and Code Smells run aggregated, each completes after exactly 1 valid submission.
- When every existing SRP, ISP and Structured Concurrency fixture runs, its scores and findings equal `resources/baseline.json`.

## Definition of Done

- [ ] The execution plan lists every fixture changed because an exception step was removed.
- [ ] `mise run lint:check` and `mise run test` pass.
