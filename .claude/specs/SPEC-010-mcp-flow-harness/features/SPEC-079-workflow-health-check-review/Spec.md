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

The workflow health check repeats instructions when the same step runs for several targets. The model must associate the source analysis, output contracts and submission IDs despite that repetition. Present the ready work once per workflow, list the assigned targets once, and give each pending submission its own checklist row. Use the existing flow engine and the existing non-workflow health check.

## Input / Output

| | Contract |
| --- | --- |
| Input | An unwritten fixture or proposed write, its project context, the real analysis and ready work returned by the selected workflow, and the run's flat submission IDs. |
| Model input | Prospective source once, one instruction section per workflow, one assignment list, one checklist with task-specific facts, and one appended JSON Schema with reusable named-output definitions. |
| Model output | Existing `flow_next` arguments with `outputs.submissions` records containing `id` and `result`. The ID addresses a step instance. The result contains that step's original named outputs. |
| Gate output | The selected checker returns its existing gate outcome. An incomplete workflow remains an incomplete review. |

## User Stories

### Read a batch and submit its results

As the review model, I want to see which workflows apply to each target and which analysis goes with each task so I can return the correct named outputs for each ID.

- Two targets sharing a task see its instructions once in their workflow section. Each target appears once in the assignment list with its applicable workflows.
- Each presented step instance appears once in the checklist with the ID from the run, the target, the task and the relevant analysis facts. Each selected member or inspection maps to its own existing step instance where the workflow defines it that way.
- The appended schema describes each distinct named-output contract once. Field descriptions stay with their fields. Concrete target names, member names and submission IDs are supplied as task data. The server checks the ID against the eligible work and validates the result against that step's own contract.
- A fixture submission using the captured IDs and anticipated results validates and advances the run with the original step identities and outcomes.

### Correct a submission in the same conversation

As the review model, I want feedback that names the missing or rejected results so I can complete the batch using the instructions already in context.

- For a call which submits a valid result, omits a sibling and sends an invalid result for another sibling, save the accepted result and identify the omitted and rejected IDs. Give the specific validation reason and correction for the rejected result.
- Feedback reuses the instructions already shown for still-pending steps. Newly eligible work gets its own instructions. A request for ready work without a submission still supplies the full instructions it needs.
- A corrected submission advances the same run. A finished step stays complete and existing attempt accounting applies. A malformed MCP argument retains the existing tool error contract. A valid tool call with partial step rejection returns correction feedback in its result.
- Retrying a write after the review conversation ends starts a fresh isolated review.

### Select the health checker

As a maintainer, I want the active health-check setting to select exactly one checker so the existing non-workflow path remains reliable while the workflow path is repaired.

- `legacy` selects the existing non-workflow checker, tool set and gate behavior.
- `workflow` selects the repaired flat workflow checker. The health-check configuration exposes these two choices. Each checker handles its own failure.
- The repaired workflow path replaces the unreleased health-check presentation. Standalone workflow callers retain their existing configured contracts.

## Connects To

| Direction | Contract |
| --- | --- |
| Upstream | Write gate and workflow-owned source analysis provide the proposed source, context and applicable work. |
| Downstream | The model consumes the prompt. The existing flat mapper, validators, state and scoring handle the results. |
| Related specs | SPEC-045 defines aggregate execution, SPEC-052 defines partial recovery, and SPEC-068 defines flat submissions. |

## Diagrams

```mermaid
flowchart LR
  Gate[Write gate] --> Mode{Configured mode}
  Mode -->|legacy| Legacy[Existing non-workflow checker]
  Mode -->|workflow| Flow[Existing flow engine]
  Flow --> Prompt[Workflow sections, assignments, checklist, schema]
  Prompt --> Model[Model client]
  Model -->|Flat submissions| Flow
  Flow -->|Outcome| Gate
  Legacy -->|Outcome| Gate
```

```mermaid
sequenceDiagram
    participant C as Review client
    participant E as Flow engine
    C->>E: flow_start with fixture input
    E->>E: Run analysis and select eligible work
    E-->>C: Present initial batch
    C->>E: flow_next with partial results
    E->>E: Validate, save accepted work and recompute eligibility
    E-->>C: Report missing or rejected IDs and instructions for new work
    C->>E: flow_next with corrections
    E-->>C: Next ready work or terminal outcome
```

## Definition of Done

- [ ] The real fixture produces the reviewed prompt layout through the production tool and review paths.
- [ ] Scripted submissions prove correct routing, partial retry and completion through the same run.
- [ ] Offline write-gate checks cover both health-check modes.
- [ ] One live run with the existing Codex profile (`gpt-5.6-terra`) records outcome, submissions, retries, turns, tokens and timing after the mechanical checks pass.

## Technical Requirements

- Preserve authored instruction identity and model-visible facts through step preparation. Group presentation by authored definition. Source-specific interpretation belongs to review operations. Keep one general workflow execution and scoring path.
- Keep assignment labels separate from flat submission addresses. Reuse the ready batch selection, flat ID mapping and step validation.
- Use the eligible batch before and after a same-conversation submission to distinguish corrections from newly presented work. A step can have an ID before its batch is selected, so ID allocation alone cannot identify previously presented work.
- Keep workflow rules, classifications, scoring, and standalone nested submissions outside this repair. A Swift rewrite, cross-conversation recovery, broader live sweeps and new model integrations are separate work.

## Test Plan

| Existing entry point | Cases |
| --- | --- |
| Registered `flow_start` and `flow_next` | Start a real fixture with its support sources. Check assignment scope, actual analysis, ID coverage and each result schema. Submit anticipated payloads. Exercise full acceptance, a partial submission with accepted, rejected and omitted work, newly eligible work, and correction in the same run. Assert completion and persisted outputs against fixture-owned expectations. |
| Pre-write gate | Exercise both configured routes offline using the existing unwritten-source and mode-selection tests. Check selected tools, gate outcomes and failure behavior. |
| Existing live runner | After the offline suite and lint pass, run fixture-1 once through the workflow gate with `--live --model codex --mode workflow --fixture fixture-1`. The `codex` profile selects `gpt-5.6-terra`. Examine the model's responses directly and record discrepancies separately from the fixture's expected output. |

The reviewed fixture-1 preview illustrates the layout. Its generated IDs and absolute paths vary across runs. Capture the actual starting batch and build scripted addressing from that batch.
