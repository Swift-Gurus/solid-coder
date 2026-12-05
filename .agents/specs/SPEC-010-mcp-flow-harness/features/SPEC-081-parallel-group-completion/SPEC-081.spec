---
number: SPEC-081
feature: parallel-group-completion
type: feature
status: in-progress
parent: SPEC-010
blocked-by: []
blocking: []
---

# Parallel group completion without model polling

## Description

A parallel group holds its parent workflow until every child in the group settles. The engine or host waits for child progress and resumes the driver when it has a launch to perform, a result to consume, or a terminal outcome. This removes the model requests spent alternating between timer calls and output-free `flow_next` calls.

## Input / Output

| Direction | Format, location and consumer |
| --- | --- |
| Author → engine | The existing YAML `execution: {mode: parallel}` declaration defines the boundary. The parallel file-review bundle declares this mode on its rule include. The existing `delegate` field and project TOML select the worker. |
| Engine → worker | MCP starts configured sessions or supplies the host with issued native subagent offers. Workers start the assigned workflow with the provided delegation ID and submit child outputs using their own run IDs. |
| Worker → engine | The durable child run records its outcome and validated outputs. A host completion notification can trigger reconciliation of that record. |
| Engine → parent driver | While the group is active, the driver receives actionable launches or work within the group. After all children settle, it receives the next parent step or terminal result. |
| Live harness → reviewer | The existing fixture cases capture outcomes, parent and worker token usage, elapsed time, and a trace of workflow and native tool calls. |

## User Stories

### US-1: Finish the active parallel group before continuing

As a workflow author, I want an active parallel group to hold its parent until all child work settles so that the group finishes before any later parent work.

- **AC1** Once a parallel boundary is ready and admits work, an ordinary parent step outside it stays withheld even if all its dependencies are satisfied. This applies to both model and engine steps. Existing work required to enter the group can run before it starts. A step within the group can run when its dependencies are satisfied. An empty or skipped expansion releases the boundary immediately.
- **AC2** A group with two child invocations releases the parent after both settle. A successful group exposes each validated result once in original include and item order, regardless of completion order. If a required child exhausts its attempts, the parent returns failure after the remaining children settle and withholds subsequent parent work. Cancellation and deadlines settle outstanding work through the existing ownership rules.
- **AC3** Stop remains blocked for a driver that owns an active group, including a session that owns native grandchildren. Waiting consumes neither a workflow model turn nor a step attempt. A waiting coordinator yields the worker capacity its descendants need and resumes productive work when capacity is available.

### US-2: Wait in the engine or host

As the workflow driver, I want to resume when I can act on a child outcome or launch so that an unchanged wait state consumes zero model requests.

- **AC4** In session mode, MCP launches the work and keeps the parent advance pending whenever the group has nothing actionable for the driver. The session supervisor continues filling available slots and reconciling children. The call returns when the parent can act or the workflow has a terminal outcome. A partially completed group made entirely of session workers does not require a parent request.
- **AC5** In subagent mode, the driver receives offers for available slots and the host waits for real worker completion when all offered work is launched. A completion can lead to a collect call. A freed slot with a new offer can wake the driver to launch the next child. Temporary slot shortages, repeated unchanged state, and intermediate child progress that cannot release work cause no model requests. Codex launches each delegated worker with `fork_turns: "none"`.
- **AC6** If the parent connection drops while the group is active, reconnecting attaches to the same group and existing child assignments. The engine checks recorded outcomes before creating retries. Duplicate notifications and a completion that races with subscription preserve a single publication per invocation. A genuine timeout or unavailable host capability returns a recoverable or terminal error with a specific reason under the existing attempt and deadline rules.

### US-3: Measure the impact on the same review fixtures

As a maintainer, I want a before-and-after comparison on both saved review fixtures so that I can verify which model requests and tokens the change removed.

- **AC7** Both fixtures pass their existing finding and severity expectations in session and subagent mode. Each eligible worker receives its exact prepared source. The trace shows zero parent requests made solely to check for progress and zero parent model-authored timer calls. A collect request caused by a recorded completion and a request that delivers a new launch remain valid.
- **AC8** The report compares the saved runs and the reruns for all four combinations. It includes parent and worker model requests, cached input, uncached input, output, total tokens, elapsed seconds, worker counts, configured slot limits, and observed peak concurrency. Each before-and-after pair uses the same fixture, expectations, profile and worker limit. Report changes in inherited context and DRY candidate workload alongside the measurements. The report identifies unavailable measurements and distinguishes model costs from time spent waiting in tools.

## Connects To

| Direction | Existing contract |
| --- | --- |
| Upstream | [SPEC-080](../SPEC-080-parallel-workflow-delegation/SPEC-080.spec) defines worker selection, durable assignments, child output validation and Stop ownership. This follow-up replaces its independent-parent-work and one-second model poll behavior for parallel boundaries. |
| Runtime | The session supervisor schedules detached workers. The host launches native subagents. Both paths can use the child lifecycle already recorded by the flow engine. |
| Downstream | Parent consumers keep their typed result envelopes and order. Stop, replay and retry use the durable ownership records while a call or host wait is pending. |
| Verification | The existing live review cases use the two shared fixture expectations, one workflow, and TOML to switch worker mode. The saved traces provide the polling and token baseline. |

## Diagrams

```mermaid
flowchart LR
    P[Parent run] --> G[Active parallel group]
    G --> S[MCP session supervisor]
    G --> H[Native subagent host]
    S --> C[Durable child outcomes]
    H --> C
    C --> J[Validate and join outcomes]
    J --> R[Release next parent work]
```

```mermaid
flowchart TD
    A[Group prerequisites complete] --> B[Admit eligible invocations]
    B --> C{Outstanding children?}
    C -->|None| F[Release parent or return failure]
    C -->|Yes| D{Actionable group work?}
    D -->|Yes| E[Dispatch launches or run group work]
    E --> C
    D -->|No| W[Wait in engine or host]
    W -->|Lifecycle change| C
```

```mermaid
sequenceDiagram
    participant P as Parent driver
    participant M as MCP engine
    participant H as Native host
    participant W as Children
    P->>M: Advance into the parallel group
    alt MCP sessions
        M->>W: Launch available sessions
        Note over P,M: Parent call remains pending while the supervisor dispatches and joins
        W->>M: Submit authoritative child outcomes
        M-->>P: Return next parent work after the group settles
    else Native subagents
        M-->>P: Return actionable launch offers
        P->>H: Start workers with fresh context
        W->>M: Submit authoritative child outcomes
        H-->>P: Report worker completion
        P->>M: Collect after completion
        M-->>P: Offer queued workers or release the settled group
    end
```

## Definition of Done

- [x] Public MCP tests show that a ready independent model step and an engine step outside the active group wait until both held children settle.
- [x] Recovery, capacity, and Stop tests pass for both worker modes and a nested coordinator.
- [x] All four configured live review cases pass their existing expectations and the zero-polling trace assertions.
- [x] The live report records before-and-after usage with separately attributable parent and worker totals.
- [ ] The YAML reference explains the parallel barrier and the configured release checks pass.

The [live comparison](../../../../../.solid-coder/.artifacts/test/review-mode-comparison/2026-12-03/spec-081-live-comparison.md) preserves the four completed captures. The repository-wide formatter reports 42 pre-existing paths outside the SPEC-081 changes.

## Technical Requirements

- Gate parent readiness before executing automatic steps or rendering model steps. Retain enough group identity in the resolved run to enforce the same boundary after restart. Use the existing include and group dependency rules to decide when the boundary can be entered. Preserve child expansion cardinality, typed inputs, execution-mode overrides and scoring.
- Drive the wait from child state changes. Transitions worth surfacing include a new launch offer, group work becoming ready, a terminal failure, and group settlement. Keep the race between checking the state and registering the wait covered. The stored child outcome remains authoritative for acceptance.
- Verify the actual configured MCP and native host waiting paths before choosing the transport mechanism. A pending parent call must be cancellable and leave capacity for child MCP calls, the detached supervisor and Stop. If a host imposes a shorter request deadline than the run, resume waiting in the transport or host adapter. A recurring timeout returned as a model instruction would reintroduce the measured cost.
- Preserve valid `flow_start` and `flow_next` submissions. Change the parent wait contract and model-facing instructions together. For native dispatch, correlate host completions with issued assignments and current attempts. Reconcile mixed session and native workers under one group boundary.

## Test Plan

### Unit Tests — Parallel readiness and wait transitions

- When a ready group has one running child and the parent has an independent model step and an independent engine step, advancing the run withholds both parent steps and records neither as started. **(AC1)**
- When an empty or skipped group is reached, advancing the run returns the next ready step without creating workers or entering a wait. **(AC1)**
- When one of two successful children finishes and the other remains active, reconciling leaves the group active, then publishing both results releases the parent in original source order. **(AC2)**
- When a required child exhausts its attempts while its sibling is active, reconciling holds the parent until the sibling settles and then returns the failed assignment. **(AC2)**
- When a held group receives a deadline or cancellation, processing the transition settles its owned assignments and releases the driver with the recorded terminal outcome. **(AC2, AC6)**

### Integration Tests — Session and native host transport

- When three session children are ready and capacity is two, advancing the parent keeps its call pending while a third child starts after a slot opens, then returns the next parent step after all three settle. **(AC4)**
- When two subagents hold both slots and a third is queued, the host wait surfaces a completion and delivers the third offer once, then releases the parent only after all three outcomes settle. **(AC5)**
- When a group has both a session worker and a native worker, receiving the native completion while the session remains active keeps the boundary closed without a timer-driven callback. **(AC2, AC4, AC5)**
- When a session waits on native grandchildren at a one-slot configuration, requesting Stop for either owner blocks while a grandchild can still start and finish. **(AC3, AC5)**
- When child completion races with wait registration or arrives twice after the parent reconnects, advancing the same group publishes the recorded child once. **(AC6)**
- When a parent connection is cancelled during a wait, reconnecting with the same run attaches to its recorded group without duplicating live workers or consuming an attempt. **(AC3, AC6)**

### Live Tests — Existing review fixtures

- When each existing fixture runs with `parallel_delegate = "session"` and again with `parallel_delegate = "subagent"`, collecting the reports verifies the configured worker mode, source delivery, existing findings, and zero parent polling or timer requests. **(AC7)**
- When the four reruns finish, comparing their captures to the matching saved cases reports parent and worker usage, configured limits, achieved concurrency and elapsed time for each pair, including any differences in selected DRY work or inherited context. **(AC8)**
