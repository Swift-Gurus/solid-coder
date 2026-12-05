---
number: SPEC-082
feature: policy-defaults-and-dispatch-axis
type: subtask
status: ready
parent: SPEC-086
blocked-by: [SPEC-067, SPEC-071]
blocking: [SPEC-084]
---

# Policy Defaults and Independent Dispatch Axis

## Description

Adds configurable defaults for workflow execution, presentation and dispatch, and makes dispatch (`inline` | `parallel`) a separate policy setting from execution. This removes the current rule that forces children of a parallel parent to granular execution, so a delegated child can run aggregated. It supplies the policy that SPEC-084 uses to plan batched assignments. Terms follow the SPEC-086 glossary.

## Input / Output

| | Detail |
|---|---|
| Input | `[flow_engine.defaults]` in `.solid-coder/config.toml` (through SPEC-071 layering); workflow YAML `execution`, `presentation` and dispatch declarations at include site and workflow root. |
| Output | For every workflow scope in a run: the effective execution, presentation and dispatch, each with its origin (`include`, `root`, `inherited`, `config`, `builtin`). Stored in the run snapshot at run start and consumed by include resolution, delegation planning (SPEC-084), aggregate planning and the audit record. |

## User Stories

### US-1: Resolve policy from YAML, config and built-in defaults

As the system, when a run starts, each scope's execution, presentation and dispatch are resolved independently from the declared, inherited, configured and built-in values, and recorded with their origin.

**Acceptance Criteria:**

- **AC1** `[flow_engine.defaults]` accepts `execution` = `granular` | `aggregate`, `presentation` = `individual` | `combined`, and `dispatch` = `inline` | `parallel`. A missing key or table resolves to `granular`, `individual` and `inline`, so a repository without the table behaves exactly as today.
- **AC2** Each axis resolves with this precedence: include-site declaration > included workflow's root declaration > enclosing scope's effective value > `[flow_engine.defaults]` > built-in default.
- **AC3** A child under a parallel-dispatched parent keeps its own explicit or inherited execution and presentation. `execution: aggregate` with `dispatch: parallel` is valid and resolves without error.
- **AC4** A child that explicitly declares `execution: granular` under a parallel parent resolves to granular.
- **AC5** An unknown value, for example `execution = "turbo"`, fails configuration loading before any run starts. The error names the full key `flow_engine.defaults.execution` and the config file path.
- **AC6** `dispatch: parallel` with no worker capability (see the SPEC-086 glossary) fails at run start. The error names the missing capability. The run never falls back to inline.
- **AC7** At run start, the run snapshot stores every scope's effective execution, presentation and dispatch with its origin. Replay and status read only the snapshot, so a later change to `.solid-coder/config.toml` affects new runs only.

## Technical Requirements

- Extend the existing `[flow_engine]` config model and decoder with a `defaults` table. Do not add a separate config reader. Values reach the engine through the SPEC-071 layered lookup.
- Today `parallel` is a value of the execution enum. Introduce dispatch as its own axis, and migrate existing `execution.mode: parallel` YAML to mean `dispatch: parallel`, with execution and presentation inherited, so current parallel bundles keep their behaviour.
- Remove the forced-granular override for children of a parallel parent from include policy resolution and from nested include resolution merging.
- Config defaults join the SPEC-067 inheritance chain as the outermost enclosing scope. Explicit-versus-omitted flags must survive parsing and snapshots; never infer explicit intent from an already-defaulted value.
- Record origin per axis in the existing policy audit event (SPEC-067). Do not create a new event stream.
- Follow the repository coding rules: TDD (red, green, refactor, then a mutation check), no default-constructed dependencies, protocols with at most 2-3 methods and one cohesion group.

## Connects To

| Direction | Spec / module | Relationship |
|---|---|---|
| Upstream | SPEC-071 | Supplies the layered `.solid-coder/config.toml` values. |
| Upstream | SPEC-067 | Inheritance and explicit-versus-omitted semantics, extended here. |
| Downstream | SPEC-084 | Reads the effective dispatch and `for_each` mode to plan assignments. |
| Downstream | Aggregate planner (SPEC-045), run snapshot, audit | Consume the effective policy and its origins. |

## Diagrams

```mermaid
flowchart LR
    Builtin[Built-in defaults] --> R[Policy resolver]
    Cfg["[flow_engine.defaults]"] --> R
    Parent[Enclosing scope effective policy] --> R
    Root[Workflow root declaration] --> R
    Site[Include-site declaration] --> R
    R --> Snap[Run snapshot: value + origin per axis]
    Snap --> Plan[SPEC-084 planning]
    Snap --> Agg[Aggregate planner]
```

```mermaid
flowchart TD
    A[Axis: execution / presentation / dispatch] --> B{Include site declared?}
    B -- yes --> Z[Use it, origin include]
    B -- no --> C{Workflow root declared?}
    C -- yes --> Y[Use it, origin root]
    C -- no --> D{Enclosing scope exists?}
    D -- yes --> X[Inherit, origin inherited]
    D -- no --> E{Config default set?}
    E -- yes --> W[Use it, origin config]
    E -- no --> V[Built-in, origin builtin]
```

## Test Plan

### Unit Tests — Policy resolution
- When `[flow_engine.defaults]` is absent, a workflow with no declared modes resolves to granular / individual / inline with origin `builtin`.
- When the config sets aggregate / combined / parallel, a workflow with no declared modes resolves to those values with origin `config`.
- When the workflow root declares granular and the config says aggregate, execution resolves to granular with origin `root`.
- When the include site declares individual and the workflow root declares combined, presentation resolves to individual with origin `include`.
- When the parent dispatch is parallel and the child declares aggregate, the child execution resolves to aggregate.
- When the parent dispatch is parallel and the child explicitly declares granular, the child execution resolves to granular.
- When existing YAML declares `execution.mode: parallel`, it resolves to dispatch parallel with inherited execution.

### Unit Tests — Config loading
- When the config sets `execution = "turbo"`, loading fails with an error naming `flow_engine.defaults.execution` and the file path.
- When dispatch is parallel and no worker capability exists, run start fails with an error naming the missing capability.

### Unit Tests — Snapshot
- When a snapshot recorded under old defaults is replayed after the config changes, the effective policy and origins are unchanged.

## Definition of Done

- [ ] The existing parallel and aggregate bundle compatibility suites pass unchanged.
- [ ] `mise run lint:check` and `mise run test` pass.
