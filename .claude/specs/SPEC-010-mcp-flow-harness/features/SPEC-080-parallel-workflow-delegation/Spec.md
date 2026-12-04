---
number: SPEC-080
feature: parallel-workflow-delegation
type: feature
status: ready
parent: SPEC-010
blocked-by: []
blocking: []
---

# Parallel workflow delegation

## Description

Any workflow discoverable by the engine can be used as a parallel child, including a workflow added to a project after installation. A workflow author can assign each resolved workflow invocation to one subagent in the current session or to one new session launched by MCP. The parent prepares inputs once, advances independent work while children run, and stays active until every delegated invocation settles.

## Input / Output

| Direction | Format, location and consumer |
| --- | --- |
| Workflow author → engine | YAML include step with `delegate: session` or `delegate: subagent`, or a group with `execution.mode: parallel`. The include can use the existing `depends_on`, `for_each`, `when` and `with` fields. |
| Parent → worker | A start instruction names one workflow and one delegation ID. The parent run owns the snapshot of the bound JSON inputs for the lifetime of that assignment, including retries. The child reads those inputs as workflow parameters. |
| Engine → current driver | A ready response can carry both ordinary parent steps and subagent launch instructions. A waiting response gives the number of outstanding children and the delay before the next poll. |
| Child → parent workflow | Validated child outputs reach existing consumers through `workflows.<alias>.results` in the include's publishing scope. Each entry carries the original instance ID, item and outputs. |
| Engine → operator | The parent event log links each admitted delegation to its own run evidence under `<parent-run-dir>/logs/delegate/<id>/`. Child records survive a process restart. |

## User Stories

### US-1: Delegate each selected workflow with its prepared inputs

As a workflow author, I want one delegate for each resolved workflow invocation so that I can add a workflow package and use its declared inputs and outputs in either worker mode.

- **AC1** A newly added workflow can be delegated by its discovered ID with its own parameter names, steps and output schemas. Adding its package and the parent's include is sufficient. An explicit selector on an include delegates the workflow even outside a parallel group. Inside a parallel group, the include inherits `[flow_engine].parallel_delegate` unless it supplies its own selector. The proposed default is `session`.
- **AC2** A non-iterated include produces one delegate. Two includes that each iterate over two eligible items produce four delegates, one for each resolved invocation. Existing selectors retain their selection and scope rules. Skipped invocations and empty expansions start zero workers. The existing batch presentation option preserves this cardinality.
- **AC3** The parent resolves each child’s declared bindings against the eligible item, parent parameters and completed step outputs. The child receives the bound JSON values with their original types, including text that exists only in the parent run. Its steps can consume those values immediately. Preparation runs once per parent.

The executable example adds two project workflows. One returns an integer invoice total. The other returns a list of delivery records. The parent includes each by ID and can acknowledge the batch while both are running. The file-review bundle applies the same contract to its existing rule selector. [Ordinary workflow example](../../../../../testSupport/integration-tests/mcp/parallel_delegation/fixtures/fixture-2/parent/workflow.yaml) · [File-review example](resources/parallel-file-review.yaml)

### US-2: Launch workers and keep the parent moving

As the parent workflow driver, I want to launch child workflows and complete other ready steps so that only consumers of unfinished work have to wait.

- **AC4** In subagent mode, the current driver receives a distinct isolated `flow_start` instruction for each dispatchable workflow. Each subagent calls `flow_start` for its assigned workflow. It then calls `flow_next` with its child run ID after each step until the workflow finishes. If two workflows are ready and two worker slots are available, the second can start while the first is still running.
- **AC5** In session mode, MCP launches the workers automatically and returns control to the parent while they run. With three ready assignments and `max_parallel_sessions` set to two, the third starts when a slot opens.
- **AC6** A delegated session can itself drive a parallel subagent include. The middle session receives the inner launch instructions and remains active until its own children settle.
- **AC7** A step that depends only on preparation becomes available while children run. A group-dependent step stays blocked until all required child outputs are accepted. A parent with no remaining independent work receives a wait response. Polling that wait consumes no model turn or step attempt.
- **AC8** Stop is denied for a parent with any outstanding delegation, even when the parent has no downstream consumer. The same rule applies to a coordinator with an active grandchild.

### US-3: Collect results and resume interrupted workflows

As a workflow operator, I want to trace each result to a recorded child run so that I can resume an interrupted parent workflow and explain its outcome.

- **AC9** Only validated results from the assigned terminal child run are published. Reverse completion order produces the same ordered instance IDs, items and declared output values as the equivalent inline workflow.
- **AC10** Every admitted invocation has its own log directory and parent event, including a queued invocation that fails to start. A started child has the same workflow snapshot, metadata, event history and produced artifacts as an ordinary run. Nested delegates log under their immediate owner.
- **AC11** Redelivering a start for the same active attempt resolves to one child run. Restarting the parent after child completion publishes that result once. A claim for the wrong workflow, parent or project, or a result from a closed attempt, leaves the assignment unchanged.
- **AC12** A failed launch, lost worker or rejected output follows the assignment's attempt and timeout policy. Accepted siblings retain their results. If a required child exhausts its attempts, its consumers stay blocked and the parent reports the failed assignment after the remaining children settle. A parent deadline or cancellation closes new admissions and settles existing work before release.

## Connects To

| Direction | Existing contract |
| --- | --- |
| Upstream | Workflow discovery and include expansion select the workflow, item and source order. Parent parameters, completed step outputs and the include's bindings provide the input values. SPEC-035 and SPEC-037 own those contracts. |
| Integration | SPEC-028 supplies isolated runs and prompt-based delegates. SPEC-048 requires a correlated MCP child run. The configured session backend and the current host's subagent capability provide the two launch paths. |
| Downstream | The parent DAG, existing include consumers and rule scoring read accepted outputs. Stop checks and replay read the owning run's outstanding assignments. Existing aggregate consumers retain SPEC-045's published contract. |

## Diagrams

```mermaid
flowchart LR
    Catalog[Workflow catalog and include policy] --> Engine[Flow engine]
    Inputs[Prepared parent outputs] --> Engine
    Engine --> Host[Current driver and subagents]
    Engine --> Sessions[MCP session launcher]
    Host --> Runs[Child run records]
    Sessions --> Runs
    Runs --> Parent[Dependent steps and output consumers]
    Runs --> Stop[Stop and replay]
```

```mermaid
flowchart LR
    P[Prepare inputs] --> S[Included workflow A]
    P --> O[Included workflow B]
    P --> H[Independent parent step]
    S --> J[Both child runs complete]
    O --> J
    J --> F[Dependent parent step]
    H --> F
```

```mermaid
sequenceDiagram
    participant P as Current session
    participant E as Flow engine
    participant W as Child worker
    P->>E: Advance parent
    E->>E: Record assignment and inputs
    alt Subagent
        E-->>P: Child launch instruction and independent work
        P->>W: Spawn subagent with its start call
    else Session
        E->>W: Launch configured session asynchronously
        E-->>P: Independent work
    end
    W->>E: flow_start with issued delegation ID
    P->>E: Submit independent parent output
    E-->>P: Wait while required child is active
    W->>E: flow_next with child run ID and outputs
    E->>E: Validate and reconcile child outcome
    P->>E: Advance parent
    E-->>P: Newly ready consumer or terminal result
```

## Definition of Done

- [ ] The YAML reference documents delegation for ordinary project workflows and links to the bundled file-review example.
- [ ] The automated acceptance suite is green and the execution plan records the commands, results and any outstanding release checks.
- [ ] Evidence from the configured host identifies the parent and child runs for session, subagent and nested execution.
- [ ] The existing aggregate bundle, unlinked isolated runs and legacy delegate steps pass their compatibility suites.

## Technical Requirements

- Use the existing include expansion and condition results as the source of invocation identity. Bind values against the prepared parent snapshot before handing work to a launcher. A child starts at the normal entry point of the selected workflow.
- The subagent launch response exposes a `delegations` array. Each element carries a tool and its arguments, for example `{"tool":"flow_start","arguments":{"flow":"count-items","isolated":true,"delegation_id":"d1"}}`. The session launcher passes the same call to its worker. The ID resolves the snapshot on the server. The worker then submits outputs using the child run ID on `flow_next`.
- Parent outputs use the existing submission format for the parent steps returned in the same response. An output-free parent advance can return `{"status":"waiting","wait":{"outstanding":2,"retry_after_seconds":1}}`. The delay is a finite positive number of seconds. The example value is illustrative.
- Record admission before handoff. Keep the parent run, include instance, worker mode, attempt and child run ID correlated across processes. Reconcile pending admissions against existing child state on resume. Use the current attempt and run identity when accepting a result. Existing unlinked isolated runs continue to resolve at their established location.
- The host launching a subagent must expose its launch capability and the flow tools. A missing capability is a launch failure identifying the affected assignment. Apply existing concurrency limits at dispatch and keep waiting ancestors from occupying the worker capacity needed by descendants.

## Test Plan

### Unit Tests — Include expansion and input binding

- When two newly discovered workflows each iterate over two eligible items, expanding both includes creates four assignments with distinct IDs covering every workflow/item pair exactly once. **(AC2)**
- When a parent includes a newly discovered workflow once without iteration, advancing the parent produces one assignment for that exact workflow ID. **(AC2)**
- When an include's condition excludes one of three items, expanding that include creates assignments for only the two eligible items. **(AC2)**
- When an iterated workflow receives an empty array, advancing the parent releases its include dependency with an empty result collection. **(AC2)**
- When two eligible items have distinct source identities, switching between short iteration syntax and batch presentation with valid labels produces the same two assignments. **(AC2)**
- When an include binds an item object, a parent string and a prepared array, starting the child exposes the exact values under the parameter names declared by the include. **(AC3)**

### Integration Tests — Worker launch and MCP

- When a project adds two ordinary workflows with different IDs and output schemas, running their parent in each worker mode starts each discovered workflow once and accepts each workflow’s declared output. **(AC1, AC4, AC5, AC9)**
- When a direct include selects subagents in a project configured for sessions, advancing the parent returns a subagent start instruction for that include. **(AC1)**
- When a parallel include omits its selector, advancing with each configured mode uses that mode and advancing with the setting absent uses sessions. **(AC1)**
- When two subagent assignments are ready, advancing the parent supplies two isolated start calls with distinct delegation IDs and each child advances its own run. **(AC4)**
- When three sessions are ready with a limit of two, holding the first two open leaves the third queued until one worker finishes. **(AC5)**
- When a session owns a parallel subagent include, advancing that session issues the grandchild start calls to the middle session and keeps both ancestors active until the grandchildren settle. **(AC6, AC8)**
- When a worker host lacks the selected launch capability, dispatch records a failed attempt identifying that invocation. **(AC12)**

### Integration Tests — Parent scheduling and Stop

- When a child is held open after preparation, advancing the parent exposes the step whose only dependency is preparation and withholds the step that also depends on the child. **(AC7)**
- When only a held child remains, polling the parent three times returns the outstanding count and a positive retry interval each time with unchanged turn and attempt counts. **(AC7)**
- When a parent with no downstream consumer still owns a child, requesting Stop blocks until that child settles and then permits exit. **(AC8)**
- When the first of two required children finishes, advancing the parent still withholds the group consumer until the second child succeeds. **(AC7)**

### Integration Tests — Publication, audit and recovery

- When children finish in reverse source order, advancing the parent yields the same ordered result envelopes as the inline control. **(AC9)**
- When a worker reports success before its child reaches terminal success, advancing the parent leaves its consumer blocked. **(AC9)**
- When two inputs share a display label, inspecting their records finds distinct delegation directories linked to the parent and the corresponding workflow snapshot, metadata and child events. **(AC10)**
- When a queued worker fails to start, inspecting the parent's admission event and delegate directory identifies the attempt and launch failure. **(AC10, AC12)**
- When a process restarts after admission but before claim, delivering the same start twice resolves one child run with the original bound inputs. **(AC11)**
- When the child finishes before the parent publishes its result, restarting and advancing the parent twice exposes exactly one result for that assignment. **(AC11)**
- When a caller supplies another workflow, parent or project identity for a delegation, attempting to claim it fails and leaves the original assignment available to its owner. **(AC11)**
- When a lost worker times out or a child submits an invalid output, retrying the affected assignment leaves the accepted sibling's result and attempt count unchanged. **(AC12)**
- When a required child exhausts its attempts with a sibling active, advancing after that sibling settles returns parent failure identifying the failed child and withholds its success-dependent consumer. **(AC12)**
- When cancellation or the parent deadline closes an outstanding attempt, delivering a late result leaves its terminal outcome and publication count unchanged. **(AC11, AC12)**

### End-to-End Tests — Workflow execution

- When a prepared value exists only in the parent run, rendering the child's first step that references the value displays the bound data and the parent log records one preparation. **(AC3)**
- When a new child declares an array output and another child declares a number, completing both workflows preserves the array and number under their original output names. **(AC9)**
- When a real host runs two newly added workflows in either mode, inspecting the correlated child calls shows both workflows started before either completed and each advanced with its own run ID. **(AC4, AC5, AC10)**

See the [execution plan](ExecutionPlan.md) for the executable suite and delivery sequence.
