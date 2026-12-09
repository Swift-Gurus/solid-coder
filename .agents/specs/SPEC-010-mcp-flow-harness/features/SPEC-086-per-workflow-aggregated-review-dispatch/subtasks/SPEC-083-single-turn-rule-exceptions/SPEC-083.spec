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

SRP, ISP and Structured Concurrency each ask for their exception judgement in a separate model step after scoring, which forces a second model turn. This subtask moves that judgement into the first-turn classification, or into a fixed declaration where the answer is always false, so each rule finishes in one aggregate turn. It also makes a rule-wide exception optional, so a rule without one declares nothing and is never asked. Reported outcomes stay the same. Terms follow the SPEC-086 glossary.

## Input / Output

| | Detail |
|---|---|
| Input | `workflows/review/rules/srp/workflow.yaml`, `isp/workflow.yaml`, `structured-concurrency/workflow.yaml`, and their existing fixtures. |
| Output | Updated rule workflows with no separate exception step and no fixed exception declaration, and an engine that accepts a rule without an exception. Consumed by the SPEC-085 end-to-end tests and by every review that uses these rules. |

## User Stories

### US-1: Judge exceptions in the first model turn

As the system, when SRP, ISP or Structured Concurrency runs aggregated on prepared input, the exception judgement is part of the first model turn and scoring exempts excepted items.

**Acceptance Criteria:**

- **AC1** The existing offline rule flow tests and fixture expectation files of SRP, ISP, Structured Concurrency, Code Smells, Frontmatter, LSP and Unit Testing serve as the before-state; no separate baseline file is recorded.
- **AC2** A rule workflow may declare neither an exception step nor a fixed `rule.exception`. Such a rule loads, runs and is reported as not excepted, and its result carries no exception decision. Structured Concurrency has no exception step and no exception declaration.
- **AC3** SRP's first-turn classification reports, per unit, whether the facade/coordinator exception applies. SRP has no separate exception step.
- **AC4** ISP's first-turn member classification reports `is_exception` per member, described with the wording of the `classify_exception` prompt. ISP temporarily keeps its `classify_exception` step, because that step's `when` is also ISP's applicability gate (non-protocol extensions publish nothing). It is removed once rule selection can condition on step outputs.
- **AC5** When SRP's classification reports a unit as an exception, its metrics are scored without its items and the unit is reported as compliant. SRP declares no rule-level exception.
- **AC6** Excepted ISP members are excluded from the responsibility and stakeholder metrics. The width metric is unchanged. ISP's rule-level exception step is unchanged (see AC4).
- **AC7** In aggregate mode, Code Smells, SRP and Structured Concurrency each complete after exactly one valid model submission. ISP keeps its second turn until its temporary exception step is removed.
- **AC8** Every existing rule flow test and fixture expectation keeps its scores and findings. The only allowed changes to existing tests and expectations are: removed exception steps, removed fake model replies for those steps, removed fixed exception decisions, and the new required SRP `exception` output added to SRP's fake `classify_actions` replies. ISP tests keep their `classify_exception` replies and assertions. Existing rule flow test classes touched by this spec may be refactored so that workflow driving and fake-reply shaping live in shared test-support objects and the test classes only assert; this adds no new rule-workflow suites. Each changed file is listed in this spec's execution plan.
- **AC9** The fixed `is_exception: false` declarations are removed from Code Smells, Frontmatter, LSP and Unit Testing. Their scores and findings are unchanged.

## Technical Requirements

- Engine: the rule workflow structure validator no longer requires an exception source. The observation collector, rule observations, rule review result and unavailable health metric treat a missing exception as "not excepted" with no decision recorded. The result builder, health renderer, health assessor and rule result event publisher handle an absent exception. A declared exception (step or fixed) keeps today's behavior.
- Structured Concurrency: remove `classify_exception` and declare no exception.
- SRP: add a required unit-level `is_exception` boolean to the first-turn classification output schema. Its schema description states the conditions: every stored property and initializer parameter is protocol-typed; every method body purely delegates, with no business logic or branching on the unit's own mutable state; no collaborator is created internally. Remove `classify_exception`.
- ISP: replace the per-member `is_exception` schema description with the text of the removed `classify_exception` prompt (marker protocols, composition protocols, framework-constrained `@objc` protocols, test code; default implementations do not exempt additional behavior; missing evidence is not an exception; an exception is not a judgment that an empty interface is good design). Keep the existing `not_excepted` filters. Do not change the width metric. Keep `classify_exception` temporarily (applicability gate, see AC4).
- Scoring filters on `is_exception` through the existing metric scoring `when` filter, as ISP's `not_excepted` filter does today, so excepted items are not counted. A step-level metric `when` must not be used for this, because it makes the metric unavailable instead of compliant.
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

### Unit Tests — Optional rule exception (engine)
- When a rule workflow declares no exception step and no fixed exception, it loads and its result is reported as not excepted.
- When a rule declares an exception step or a fixed exception, its exception decision is recorded as before.

### Existing Rule Flow Tests — Fixtures
- When the existing rule flow tests and fixture expectations run, their scores and findings are unchanged.
- When the existing SRP, Structured Concurrency and Code Smells flow tests run aggregated, each rule completes after exactly 1 valid submission.
- When a new SRP fixture containing a pure protocol-typed coordinator runs through the existing SRP flow test with a fake reply of `is_exception: true`, its metrics are compliant.
- When a new ISP fixture containing a protocol of fewer than 6 members, all excepted, runs through the existing ISP flow test, responsibility and stakeholder metrics are compliant and width is scored as before.
- No new rule-workflow test suites are added.

## Definition of Done

- [ ] The execution plan lists every fixture changed because an exception step was removed.
- [ ] `mise run lint:check` and `mise run test` pass.

## Execution Plan

Engine (mcp-server): `RuleExceptionOutcome` wraps an optional `RuleExceptionDecision`; `RuleExceptionDeclaration` and `RuleExceptionDeclarationResolver` derive step, fixed or none; `RuleExceptionResolverFactory` selects `StepRuleExceptionResolver`, `FixedRuleExceptionResolver` or `UndeclaredRuleExceptionResolver`; the observation collector, result builder, result event publisher, completion evaluator, structure validator (at most one exception step), health assessor, renderer and unavailable health metric handle an absent exception. A rule without any exception declaration publishes skipped metrics that carry an `unavailable_reason` as unavailable, the same as a fixed exception did.

Workflows changed (exception steps and fixed declarations removed, LSP keeps an empty `rule: {}`): code-smells, frontmatter, lsp, srp, structured-concurrency, unit-testing. ISP: per-member `is_exception` description replaced; `classify_exception` kept temporarily as its applicability gate.

Existing rule flow tests and fixtures changed because an exception step or fixed decision was removed, or because suites were refactored onto shared test support (no new rule-workflow suites beyond splitting existing classes by concern):
- tests/workflows/review/rules/srp: test_srp_validation_flow.py (new required `exception` output in the fake classify_actions reply, no classify_exception step; aggregate completes after one submission), plus split files test_srp_prompt_flow.py, test_srp_rejection_flow.py and test_srp_exception_flow.py (protocol-typed coordinator fixture testSupport/flow-engine/rules/srp/fixtures/fixture-2.swift with `is_exception: true` scores zero items, compliant, no rule-level decision).
- tests/workflows/review/rules/isp: test_isp_validation_flow.py, test_isp_prompt_flow.py, test_isp_applicability_flow.py, test_isp_requirement_coverage_flow.py, test_isp_extension_review_flow.py (refactored onto shared test support; classify_exception replies and assertions kept; new all-excepted fixture keeps width scored).
- tests/workflows/review/rules/structured-concurrency: validation, prompt, task, bypass, await and aggregate flow files (classify_exception reply removed; aggregate completes after one submission).
- tests/workflows/review/rules/code-smells: validation, prompt, classification, boundaries and aggregate flow files (fixed exception decision removed; each aggregate assignment completes after one submission).
- tests/workflows/review/rules/frontmatter: validation, prompt and visibility flow files (fixed exception decision removed).
- tests/workflows/review/rules/lsp: validation, prompt, exception, recovery and fatal-call-policy flow files (fixed exception decision removed).
- tests/workflows/review/rules/unit-testing: validation, prompt, rejection, included, isolation, logic, organization, naming, doubles and records flow files (fixed exception decision removed).
- tests/workflows/review/rules/ocp, swiftui, ui-testing: refactored onto the shared contracts; their classify_exception steps and scores are unchanged.
- tests/mcp-server/harness/resolvers/test_rule_workflow_loading.py (message "at most one 'exception' step"), tests/mcp-server/health/test_health_review_assessor.py (exception outcome).
- testSupport/integration-tests/mcp/parallel_delegation/bundled_review_canned_submissions.py (canned replies for removed exception steps dropped).

New engine suites: tests/mcp-server/harness/rule/test_rule_workflow_structure_validator.py, test_rule_exception_resolver_factory.py, test_rule_exception_resolver_factory_rejection.py, test_rule_exception_declaration_resolver.py, tests/mcp-server/harness/test_undeclared_rule_exception.py, tests/mcp-server/health/test_undeclared_exception_health.py, tests/mcp-server/health/test_undeclared_exception_rendering.py.

Shared test support: testSupport/workflows/review/validation (per-concern contracts including the aggregate single-submission completion contract, aggregate wrapper writer, batch starter and submitter, harness builder, starters, runners, assertions), testSupport/workflows/review/rules/<rule> scenarios and strategy factories, testSupport/harness/rule (scope builder, step list builder, fake step outputs resolver, undeclared exception review fixture), testSupport/mcp-server/health (undeclared exception assessment). The former RuleValidationFlowContract was replaced by the contract suites.
