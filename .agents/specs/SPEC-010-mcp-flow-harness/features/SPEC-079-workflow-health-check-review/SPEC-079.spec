---
number: SPEC-079
feature: workflow-health-check-review
type: feature
status: draft
parent: SPEC-010
blocked-by: []
blocking: []
---

# Compact workflow health check and retry feedback

## Description

The pre-write health check reviews proposed source in the context of its project. In workflow mode, the model receives shared instructions once per batch and a separate submission ID for each step it must complete. The model can submit part of a batch, correct outstanding results in the same conversation, and finish the review through the existing flow engine.

## Input / Output

| | Format, source, destination and lifetime |
|---|---|
| Review input | The pre-write gate gives the selected checker the prospective source and its project context before the write. In workflow mode, source analysis supplies the targets, selected members or inspections, and their supporting facts for this review run. |
| Batch presented to the model | The review conversation receives the prospective source once. The engine presents the selected work as workflow instructions, a target-to-workflow assignment list, a checklist of step instances and one appended JSON Schema. Each checklist row binds a run-scoped ID to its target, task and analysis facts. |
| Model submission | The review client calls `flow_next` for the active run. Its `outputs.submissions` array contains records with an `id` from the presented batch and a `result` object containing that step’s complete named outputs. The engine validates each addressed result against the original step contract and stores accepted outputs under the original step instance for the life of the run, including retries. |
| Review output | The selected checker returns its existing outcome to the pre-write gate for this write. An unfinished workflow is an incomplete review. A write retry after the conversation ends starts a new isolated review. |

## User Stories

### US-1 — Complete the tasks in a batch

As the review model, I want instructions and source facts associated with each task so that I can submit the right result for each ID.

**Acceptance criteria**

- Targets sharing the same authored task instructions and result contract see one copy of those instructions in their workflow section for that batch.
- The assignment list contains one entry per target naming the workflows that apply to it.
- Every presented step instance has exactly one checklist row with its run-scoped ID, target, task and facts. A member or inspection selected as a separate step instance has its own row.
- The appended schema contains one definition per distinct named-output contract. Target names, member names and submission IDs reach the model as task data.
- Every model-authored workflow output property has a nonempty `description` explaining what to supply. This applies recursively to named outputs and properties in array items, alternative object shapes and referenced schemas.
- A field definition appears on its schema property once. The instructions retain the review procedure and its decision criteria.
- A valid result for a presented ID is recorded against that step instance and is available to downstream workflow steps under its original output names.

### US-2 — Finish a partially submitted batch

As the review model, I want to know which IDs still need results so that I can finish the current batch using the instructions already in the conversation.

**Acceptance criteria**

- When a submission contains a valid result alongside an invalid or omitted sibling, the valid result stays saved across retries.
- Retry feedback names each omitted ID from the presented batch as missing.
- For a rejected result, retry feedback names the ID and the validation error that the replacement result must correct.
- A retry after a submission lists only outstanding IDs and reuses the instructions already supplied.
- A request for ready work without results returns the full instructions for the outstanding IDs.
- While any ID in the presented batch is outstanding, the engine holds subsequent work. Acceptance of the final outstanding result releases the next eligible work or the terminal outcome of the same run.
- Correcting a result retains the existing per-step attempt accounting and leaves completed instances complete.
- Malformed MCP arguments receive the existing tool error.
- A well-formed tool call with a rejected step result returns correction feedback in the tool result.
- A write retried after the review conversation ends receives a fresh isolated review.

### US-3 — Select the checker for a write

As a maintainer, I want the health-check setting to select one checker so that the gate uses the configured review path and its outcome.

**Acceptance criteria**

- With `health_check_mode` set to `legacy`, the gate runs the existing non-workflow checker with its own tool set.
- With `health_check_mode` set to `workflow`, the gate runs the flat workflow review described in US-1 and US-2.
- These are the two supported choices. A failure is handled by the selected checker and produces its existing gate outcome without invoking the other checker.
- Standalone workflow callers retain their configured submission and presentation contracts.

## Connects To

| Direction | Participant | Contract |
|---|---|---|
| Upstream | Pre-write gate and checker configuration | Supply the proposed write and select its checker. |
| Upstream | Review workflows and source analysis | Supply eligible step instances, authored instructions, output contracts and item-specific facts. [Aggregate execution](../../subtasks/SPEC-045-aggregate-workflow-execution/SPEC-045.spec) owns eligibility and grouping scope. |
| Downstream | Model client and flow engine | The model consumes the presented batch. The engine routes IDs, validates submissions and persists results using [flat submissions](../SPEC-068-flat-array-flow-submissions/SPEC-068.spec) and [partial recovery](../../bugs/SPEC-052-aggregate-partial-submission-recovery/SPEC-052.spec). |
| Downstream | Pre-write gate | Consumes the selected checker’s outcome under the existing write-gate policy. |

## Diagrams

### Connections

```mermaid
flowchart LR
  Config[Health-check setting] --> Gate[Pre-write gate]
  Gate -->|legacy| Legacy[Non-workflow checker]
  Gate -->|workflow| Engine[Workflow checker and engine]
  Analysis[Workflow definitions and source analysis] --> Engine
  Engine -->|Presented batch| Client[Model client]
  Client -->|ID and named result| Engine
  Engine -->|Accepted outputs| Run[(Review run)]
  Engine -->|Review outcome| Gate
  Legacy -->|Review outcome| Gate
```

### Batch flow

```mermaid
flowchart TD
  Present[Present the selected batch] --> Call[Receive a call for this run]
  Call --> Kind{Call contents}
  Kind -->|Malformed arguments| Error[Return MCP tool error]
  Kind -->|No results| Poll[Show instructions for outstanding IDs]
  Kind -->|Results| Validate[Check IDs and validate addressed results]
  Validate -->|Valid envelope| Save[Keep accepted results in the run]
  Validate -->|Invalid address or envelope| Address[Return addressing error]
  Address --> Call
  Save -->|Attempt or turn limit reached| Outcome[Return outcome to gate]
  Save --> Pending{Any presented IDs outstanding?}
  Pending -->|Yes| Retry[Return missing IDs and rejection reasons]
  Retry --> Call
  Poll --> Call
  Error --> Call
  Pending -->|No| Advance{Next workflow state}
  Advance -->|Eligible work| Present
  Advance -->|Terminal| Outcome
```

### Partial submission in one review conversation

```mermaid
sequenceDiagram
    participant C as Review client
    participant E as Flow engine
    C->>E: Start isolated review
    E-->>C: Present a1, a2 and a3 with their contracts
    C->>E: Submit valid a1 and invalid a2
    E-->>C: a2 needs correction; a3 missing
    C->>E: Submit corrected a2
    E-->>C: a3 missing
    C->>E: Submit valid a3
    E-->>C: Next eligible work or terminal outcome
```

## Definition of Done

- [ ] The production tool and workflow review paths present fixture-1 with one assignment per target, one row per step instance and the source facts required by each row.
- [ ] Scripted submissions to the registered tools demonstrate partial acceptance, correction and completion in one run, with persisted outputs matching the fixture expectations.
- [ ] Offline gate tests exercise both configured checkers and their failure outcomes.
- [ ] After offline tests and lint pass, one fixture-1 live workflow run records the outcome, submissions, retries, turns, tokens and elapsed time using the existing Codex profile.

## Technical Requirements

- Use the existing engine’s selected batch and run-scoped mapping from submission IDs to step instances. An ID allocated to another group becomes eligible only when its batch is presented.
- Preserve authored instruction identity and output contracts when preparing steps. In bundled reviews, `prompt` supplies shared guidance and `presentation.context` supplies target-specific facts. Different instructions or different contracts may have separate sections within the same batch.
- For each submission, check the addressing envelope using the flat submission contract, validate addressed results, persist accepted outputs and determine which presented instances are still outstanding. Use each rejected instance’s validation reason in feedback. Release later work only after that outstanding set is empty, subject to the existing terminal and attempt rules.
- Source interpretation belongs to review operations. The general workflow engine retains execution, validation, persistence and scoring. The change replaces the unreleased workflow health-check presentation; rule classifications, scoring policies and standalone nested submissions keep their existing behavior.
- The feature covers a single review conversation. A Swift rewrite, cross-conversation recovery, additional model integrations and broader live sweeps are outside its scope.

## Test Plan

### Integration Tests — Batch presentation and output schemas

- When fixture-1 starts through the registered workflow tools, the client receives the prospective source once and one shared instruction section for targets with the same task and contract.
- When the engine presents fixture-1’s batch, each target appears once in the assignment list and each selected member or inspection has one checklist row with its ID and source facts.
- When a batch contains steps with distinct result contracts, the renderer emits each distinct contract once and retains the binding between each step and its task data.
- When the bundled workflows are loaded, inspection of every model-facing output contract finds a nonempty description on every named and nested property, including alternative object shapes, file-backed schemas, included workflows and model-supplied metric values.
- When SRP presents its three classifiers and facade exception decision, field meanings appear in the schema and the instructions retain the action, cohesion, stakeholder and facade criteria.
- When OCP presents its analysis and exception decision, the model receives the distinction between a concrete default argument and an internally acquired dependency, the criteria for identifying hardcoded behavior selections, and the whole-unit exception criteria.
- When LSP presents its six model-facing steps, including candidate inspection, all 28 properties have descriptions and the combined instructions and schemas retain the ownership, inheritance, override, evidence, NoOp and fatal-call criteria.
- When the client submits valid fixture results using IDs captured from that run, each original step receives its expected named outputs and the completed review matches the fixture-owned expectations.

### Integration Tests — Partial submissions and recovery

- When a batch contains three IDs, submitting one valid result and one invalid result while omitting the third saves the valid result.
- When the engine responds to that submission, its correction message lists the invalid ID with its validation error and the omitted ID as missing.
- When the client requests ready work without results after a partial submission, the response contains full instructions for the outstanding IDs.
- When one ID still needs a result, submitting a correction for a different outstanding ID leaves the same batch open with only the remaining ID.
- When the client submits the last valid correction, the same run advances with each accepted output recorded once and attempts accounted for under the existing recovery policy.
- When a client submits a batch ID that has not been presented, the engine rejects the address under the flat submission contract.
- When the client sends malformed MCP arguments, the tool returns its existing argument error.
- When an addressed result fails step validation in a well-formed tool call, the client receives correction feedback in the tool result.
- When a write is retried after its review conversation ends, the gate starts a fresh isolated run for that write.

### Integration Tests — Checker selection and live evidence

- When a proposed write is reviewed in `legacy` mode, the gate invokes only the existing non-workflow checker and uses its outcome.
- When a proposed write is reviewed in `workflow` mode, the gate invokes only the flat workflow checker and uses its outcome.
- When the selected checker fails or the workflow review is incomplete, the gate reports the existing failure or incomplete outcome without running a second checker.
- When a standalone caller requests its configured nested workflow contract, the engine presents that contract.
- When offline tests and lint pass, running fixture-1 once with `--live --model codex --mode workflow --fixture fixture-1` records outcome, submissions, retries, turns, token usage and elapsed time for the existing `gpt-5.6-terra` profile.

Use the fixture-1 preview to compare layout. Build submissions from the IDs and paths of the actual run. Assess the live model’s responses against the fixture expectations separately from tool acceptance and deterministic scoring.
