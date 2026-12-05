---
number: SPEC-078
feature: health-check-skip-for-mechanical-edits
type: feature
status: draft
parent: SPEC-001
blocked-by: []
blocking: []
---

# Skip Health Checking for Mechanical Edits

## Description

Allow the developer to let selected mechanical edits proceed without running the health checker. This covers renaming, sorting strings or constants, mechanical lint fixes, and adjusting or replacing names and values. The capability belongs at the write gate so these operations can proceed without launching a health-check review.

## Input / Output

| | Detail |
| --- | --- |
| Input | A proposed source edit and the developer's choice to skip health checking for that work. The exact control and scope remain TBD. |
| Output | The write gate permits the selected edit without invoking the health checker; the calling agent can continue the edit. |

## User Stories

### US-1: Let mechanical edits proceed without health checking

As a developer, I want to skip the health checker for selected mechanical edits so that routine cleanup does not require a review run for each change.

**Acceptance Criteria:**

- Given the developer selects the skip for renaming identifiers, the selected rename edits proceed without a health-check invocation.
- Given the developer selects the skip for sorting strings or constants, the selected sorting edits proceed without a health-check invocation.
- Given the developer selects the skip for mechanical lint fixes or name/value replacements, the selected edits proceed without a health-check invocation.
- Given no skip is selected, the existing write-gate policy applies.
- Before this draft becomes ready, define the skip control, its scope and lifetime, and whether eligibility is user-declared or automatically classified. Automatic classification and a permanent global bypass are not established requirements.

## Connects To

| Direction | Target | Relationship |
| --- | --- | --- |
| Parent | SPEC-001 | Adds developer control over health checking. |
| Upstream | Developer and calling agent | Supply the proposed edits and skip choice. |
| Related | SPEC-036 | Owns the bundled gate-on-write workflow. |
| Related | SPEC-050 | Owns legacy/workflow checker selection; the skip must be considered for both modes. |
| Downstream | Existing write gate | Allows selected edits without launching review. |

## Technical Requirements

Apply the skip decision before health-check execution. Keep the control in the shared write-gate policy rather than defining different user semantics for legacy and workflow modes. Exact request representation, persistence, and handling of mixed mechanical and behavioral edits remain TBD before implementation.

## UI / Mockup

Intended interaction: the developer tells the agent to skip health checking for a selected cleanup operation, and the agent performs that operation without a review run. Command/configuration syntax and the indication of active scope remain TBD; this draft does not select a new screen or command.

## Test Plan

### Write gate behavior

- When the selected skip covers a rename, string/constant sort, mechanical lint fix, or name/value replacement, the write proceeds and no health checker is invoked.
- When no skip is selected, existing allow/deny behavior is retained.
- When either legacy or workflow mode is configured, the selected skip prevents invocation of that checker.
- When scope, expiry, and mixed-edit policy are defined, tests cover their boundaries using the existing gate harness.

## Diagrams

### Connection

```mermaid
flowchart LR
    Developer[Developer skip choice] --> Gate[Existing write gate]
    Agent[Proposed edit] --> Gate
    Gate --> Checker[Selected health checker]
    Gate --> Write[Permit edit]
```

### Flow

```mermaid
flowchart TD
    Edit[Proposed edit] --> Skip{Selected skip applies?}
    Skip -->|Yes| Allow[Permit without health checking]
    Skip -->|No| Policy[Apply existing write gate policy]
```

## Definition of Done

- [ ] Resolve the draft choices for control, scope, lifetime, eligibility, and mixed edits before implementation.
- [ ] Deliver the skip capability and verify the acceptance criteria through the existing write-gate boundary.
- [ ] Document how the developer selects the skip and when ordinary health checking resumes.
