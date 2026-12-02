# Aggregate instruction presentation: execution plan

Status: PAUSED at the user's request on 2026-11-09. The user stopped implementation/experiments and requested a handover for a controlled Swift rewrite. See `handover-swift-rewrite-current-state-and-contracts.md` for current evidence, contracts and unresolved issues. Do not resume this plan or its diagnostic script automatically. No runtime implementation is authorized by this document alone.

## Goal and agreed layout

Render shared instructions once per workflow within the current aggregate phase, followed by one target-to-workflow assignment section, one submission direction and the existing JSON submission schema.

```text
Workflow: SRP
  [Applicable SRP instructions, each once]
Workflow: LSP
  [Applicable LSP instructions, each once]
Assignments:
  CatalogService: SRP, LSP, OCP
  CatalogReader: SRP, LSP
  CatalogService.swift: CS
[One direction to submit through flow_next]
[JSON submission schema]
```

Do not repeat assignments below individual instructions. Do not introduce model-facing I1/input_1 scaffolding. Preserve necessary per-target and per-candidate context in the single assignment section.

## A0. User-guided reference example: before implementation

This checkpoint precedes regression-writing and runtime changes.

1. Reuse saved Codex run `17452d5e9b204222bbd5aa716075a968`, first `flow_next` call `call_74ed480bcfb84a9babc90c5ecc214cca`. Do not run another model.
2. Present the complete original request, its prettified submission schema and the actual model-submitted arguments separately. Do not confuse instructions received by the model with its response.
3. Let the user guide corrections to the example. Show the complete corrected request/schema and, where corrected, response example for approval before treating them as expected artifacts.
4. Preserve originals. Until the user approves a corrected version, do not label one as the expected result or update fixture expectations.
5. The approved request/schema becomes the concrete presentation reference for validating the renderer. If response classifications are also reviewed, verify them against fixture source and supporting code before making semantic expectations. Model output is not evidence of its own correctness.
6. Reuse existing fixture-local mappings and shared assertion/reader infrastructure for eventual validation. Do not create a new runner, model-specific suite or scenario manifest.

Originals for this review are extracted into the ignored artifact directory `.solid-coder/.artifacts/test/aggregate-instruction-review/`:

- `original-request.txt`: received review instruction, unchanged.
- `original-request.md`: same instruction with the appended schema prettified.
- `original-schema.json`: extracted submission schema.
- `original-submission.json`: actual first flow_next arguments, prettified without changing values.

The original session transcript remains under `.solid-coder/.artifacts/test/codex/e2e/gate/workflow-deny-nested/20261108T031522Z-eb06269a/codex-runtime/sessions/`.

### Ideal-example review additions

The user requested a model-facing ideal variant, rather than an export of engine template bindings. `ideal-request.md` and `ideal-schema.json` in the same ignored artifact directory are proposed examples for review, not approved expectations.

- Show one workflow section per workflow and one target-to-workflow assignment list. Do not expose `params.*`, `steps.*`, `item.*`, or Shared context dictionaries.
- Put classification explanations in schema descriptions. Descriptions belong on schema properties/definitions, not inside the required-name array.
- The corrected ideal schema has a generic `results` array. Each result has a `target` value, a workflow discriminator and that workflow's `outputs` contract. Reusable definitions describe the seven workflows once; filenames, classes, selected members and analysis facts belong to source/assignment data, never schema property names, enums or constants.
- Classification explanations belong directly on the relevant fields. Preserve definitions for dependency categories, behavioral dependencies and other signals; do not hide those definitions in an enclosing task description or drop them during compaction.
- ISP member assessments and LSP type-inspection assessments are arrays of generic records. Declaration and member references are source names supplied as result values, not enumerated fixture names or internal byte-offset IDs in the schema.
- These example-level identity/envelope changes and shared schema definitions extend beyond the repeated-instructions-only runtime boundary below. Do not implement them silently. First obtain user agreement on the complete example and amend implementation scope explicitly.
- Existing `proposed-request.md` is superseded because it exposed raw template bindings; it now points to the single corrected draft rather than retaining those misleading bindings. Original captured requests and submissions remain preserved separately.
- Do not run the prepared live diagnostic until the user has reviewed the complete corrected prompt/schema. The diagnostic has not been launched.

## Boundaries

- Fix repeated instruction presentation only, initially in the nested aggregate health-check path.
- Preserve workflow wording, classification schemas, scoring, applicability, execution dependencies and source-selection behavior.
- Preserve submission addresses, recovery semantics and current schema placement.
- Leave run-ID binding, flat-format selection, schema deduplication, declaration/member identity shortening, inventory trimming and artifact retention for separate work.
- Keep the existing flat renderer and its compatibility tests unchanged in this first implementation.
- No live runs, releases, staging or commits. Keep write review enabled.

## Existing capabilities to reuse and extend

SPEC-045 already calls for shared authored instructions, typed identities and one applicability matrix. Extend that design.

| Component | Intended use |
| --- | --- |
| AuthoredStepCoordinate / AuthoredStepReading | Extend existing authored-step presentation with original template, ordered bindings and authored-definition identity; retain bound prompt and outputs. |
| WorkflowContextValue / WorkflowContextValues | Reuse ordered, named values; do not add a parallel presentation model. |
| Interpolator / ExpressionEvaluating / registered value renderers | Reuse expression evaluation and formatting; capture bindings before flattening. |
| IncludedWorkflowStepIdentities | Reuse declaration/local/execution identity relationships. |
| StepInstanceBuilder / AggregatePhaseMaterializer | Preserve metadata for ordinary instances and synthesized aggregate steps. |
| StepResultBuilder / existing batch presentation | Carry the same authored-step information to presentation. |
| AggregateAssignmentCollector | Preserve assignment collection, addresses and rejection association. |
| AggregateInstructionGroup / factory / grouper | Extend existing typed presentation grouping without weakening bound-instruction matching. |
| AggregateInstructionRenderer | Render instructions without a per-instruction applicability listing. |
| AggregateApplicabilityRenderer | Extend the existing target-to-workflow matrix with necessary scoped assignment context. |
| AggregatePromptRenderer / factory | Assemble workflow sections followed by one assignment section. |
| AggregateBatchStepRenderer / compiler / schema builders | Preserve one submission direction and the existing appended JSON schema. |
| AuthoredInstructionMatcher | Preserve its complete-bound-instruction equality contract; it is not the duplication fix. |

## A. Baseline and failing regressions

1. Inventory current callers and preserve unrelated staged/unstaged changes.
2. Run existing aggregate compiler and candidate-preservation tests.
3. Extend existing support with repeated authored tasks whose target names differ.
4. Cover two workflows with different applicability across two targets.
5. Assert one workflow section, one copy of each applicable shared instruction and one assignment section.
6. Verify candidate path, candidate identity and reviewed target stay paired.
7. Use the user-approved A0 example to make expected presentation concrete.
8. Report failing regressions before changing runtime code.

## B. Preserve template and binding metadata

1. Extend the existing authored-step types and reading interface with compatible defaults.
2. Extend the existing interpolation implementation through a narrow binding capability. Keep TemplateRendering.render available for existing consumers.
3. Reuse one expression traversal/evaluation path, not another expression parser or a heuristic that compares completed strings.
4. Derive bound instructions and captured values from the same resolution. Reconstructing the template must reproduce the previous bound authored instruction exactly.
5. Update ordinary instance construction and both existing-seed and synthesized-step paths in aggregate materialization.
6. Carry metadata through result construction and replacement paths without inheriting another step's inputs.
7. Update construction in existing factories and affected test support.
8. Preserve existing missing-reference errors, phase deferrals and legacy constructors. If metadata is absent, retain complete existing instructions rather than guessing a template.

## C. Render instructions and assignments separately

1. Identify shared authored tasks using existing typed identities. Do not group unrelated definitions by matching step names.
2. Render one workflow heading per workflow, preserving first-appearance workflow order and authored step order.
3. Render each shared instruction once, retaining all authored words and its template references.
4. Remove Applicable assignments from the individual instruction formatter.
5. Render a single assignment section: each target lists its applicable workflows once.
6. Attach necessary expression values to that target, scoped to workflow/step only when values differ. Do not repeat the applicability list or serialize full runtime contexts.
7. Preserve candidate path/unit/target associations and distinct output constraints.
8. Preserve existing correction guidance and final JSON schema. Do not repeat full instructions inside correction messages.

## D. Prove execution and recovery compatibility

1. Submit valid outputs through the real orchestrator and verify original steps complete.
2. Reject invalid classifications and retry using the existing recovery path.
3. Verify saved assignments stay saved and only pending work is presented.
4. Reconstruct the orchestrator from persisted run data and verify correct resumed bindings and presentation.
5. Run flat compatibility tests unchanged.
6. Require structural equality of nested submission schemas before and after this presentation-only change.

## E. Offline health-check rendering and validation

1. Render the saved health-check workload through production infrastructure without inference.
2. Show complete before/after requests, including assignment context and final schema.
3. Compare against the user-approved A0 request/schema reference; do not normalize away meaningful differences or replace expectations with actual output.
4. Report instruction-text, assignment-context and schema sizes separately; verify unchanged assignment counts and output contracts.
5. Run focused interpolation, construction/materialization, aggregate/candidate and recovery tests, then every group in mise run test.
6. Run non-mutating Ruff lint/format checks, git diff --check and existing offline packaging/startup checks.
7. Check offline live collection and the existing single-write harness regression; no live execution.
8. Record actual results and artifact locations in the handover, then stop for user review.

## Review and test organization

Keep interpolation, grouping, formatting and assembly in their existing owners. Use narrow interfaces across responsibilities and construct dependencies in factories. Avoid domain-specific workflow branches and prompt-text heuristics.

Extend existing aggregate compiler and candidate-preservation infrastructure. Replace assertions that require duplicated text with stronger reconstruction, association and completion checks; retain source-context checks. Tests live in tests/, dedicated support in matching testSupport/ locations. Do not create static description-presence tests or a new live suite.

Report reviewer findings that require work outside these boundaries before expanding implementation. No exclusions, review bypasses or weakened assertions are included.
