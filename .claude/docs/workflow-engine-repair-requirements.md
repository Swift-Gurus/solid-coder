# Workflow engine repair: requirements interview

Date: 2026-11-26, America/Toronto.

Status: requirements recorded using Matt Pocock's `grill-with-docs` skill. [SPEC-079](../specs/SPEC-010-mcp-flow-harness/features/SPEC-079-workflow-health-check-review/Spec.md) and the three local tickets under `.scratch/workflow-health-check-review/issues/` carry these decisions into implementation planning. This document is separate from the paused November 9 rewrite and prompt redesign.

## Confirmed decisions

1. **Repair the current engine.** The user explicitly chose repair for now, rather than starting a Swift replacement.
2. **Preserve existing workflow definitions and submission contracts unless a change is explicitly agreed.** Diagnosing a defect does not justify inventing another response envelope or rewriting unrelated workflows. Distinguish intended requirements from observed implementation behavior.

3. **An assignment maps a review target to its applicable workflows.** Each batch prompt has one `Assignments` section, with each target listed once and its applicable workflows on that row. The prompt has one instruction section per workflow, containing the tasks applicable to that batch.
4. **A retry reports what is missing or needs correction.** Within the same conversation, reuse instructions and context already shown. Identify the omitted step instances and rejected outputs by their existing submission addresses, and give the reason and correction for each rejection. Accepted results stay saved. If processing the submission makes other work ready for the first time, present its instructions once.
5. **If the review conversation ends mid-run, the next review starts from the beginning.** For the write gate, retrying the same write starts a fresh isolated review, consistent with current gate guidance. Resuming a review in a new conversation is deferred. Existing engine replay and persistence contracts are outside this decision.
6. **Keep the assignment list to target-to-workflow mappings.** Present code-analysis facts as separate model inputs, tied to the target and task that uses them. Use facts from the current run, such as the selected cast expression and its resolved ownership. The model uses those facts to classify the cast's purpose.
7. **Use the existing flat submission format for the repaired workflow health check.** Use `submissions: [{id, result}]` and the original named outputs. Each `id` identifies a ready step instance.
8. **Show each flat submission ID alongside its target and task.** The model copies that ID into the response. The assignment list remains a target-to-workflow mapping.
9. **Use the checklist layout reviewed for fixture-1.** Each checkbox represents one pending submission. Place the analysis facts that support it underneath. Treat the preview as a layout reference. Classification quality and any effect on the model remain separate validation questions.
10. **Keep exactly two health-check modes.** `legacy` continues to select the existing non-workflow checker with its current tools and gate behavior. `workflow` selects the repaired workflow checker in place. The unreleased workflow presentation and in-progress review runs require no compatibility mode, migration, or fallback. This decision concerns the write gate. Treat changes to standalone workflow consumers as separate work.

## Prompt contract

```text
Workflow: SRP
  [SRP instructions]
Workflow: LSP
  [LSP instructions]

Assignments:
  CatalogService: SRP, LSP
  CatalogReader: SRP

Review checklist:
  [One checkbox per pending step, with its submission ID and relevant analysis]
```

The engine still validates and tracks individual step instances. For example, SRP action and variable usage classifications for the same class are separate step instances within that class's assignment. Existing flat submission IDs address those step instances. The glossary records the agreed terms.

The assignment list shows scope, while checkboxes appear only on actions the model can submit.

The saved nested review provides a concrete example. The `CatalogService` assignment includes LSP. Source analysis selected `store as? MemoryCatalogStore` at line 72 and resolved the value, contract and destination as developer-owned. The LSP `classify_type_inspections` step uses those inputs and expects `classification` and `additional_info`. In flat mode, the address of that step instance goes in `id` and the two existing outputs go inside `result`. The actual ID comes from the run.

## Retry example

Given a batch requested SRP action, variable usage and stakeholder results for one class, with actions accepted, variable usage rejected and stakeholders omitted, the same-session retry presents:

```text
CatalogService · SRP
  Correct a18 (classify_variable_usage): variables must be an array.
  Submit a19 (classify_stakeholders): result missing.
```

These IDs are illustrative. Use the addresses from the active submission format. The prior response supplies the existing instructions for these steps. A rejection before any results were accepted reports the structural error and which submission needs to be corrected. SPEC-052 already owns persistence and partial acceptance. The repair adds an explicit requirement to avoid replaying instructions the current conversation already received.

## Carry-forward constraints

- The discarded ideal `results` drafts and unexecuted diagnostic script are not approved contracts or expected outputs. Do not run or implement them automatically.
- Preserve the existing flat `submissions: [{id, result}]` contract and named outputs used by the repaired workflow health check.
- Source-review experiments must use actual analysis and pending assignments from the real preparation flow, not just source text or manually copied facts.
- Do not infer classification correctness from model confidence, successful submission, deterministic scoring, or a passing allow/deny assertion alone.

## Proposed repair checkpoints

The fixture-1 layout reference is `.solid-coder/.artifacts/test/aggregate-instruction-review/fixture-1-flat-prompt-preview.md`. It uses the source, analysis facts and 30 submission IDs from an offline start of the gate workflow. The implementation must reproduce the layout from current run data. The saved classifications establish the observed result shape. Their semantic correctness requires separate source review.

1. **Capture the failing presentation.** Extend the existing candidate-prompt and flat submission tests with a production-path case. Two targets sharing instructions must get one workflow section, one assignment row each, and the correct distinct facts and IDs. Cover fixture-1's selected declarations, interface members, contract implementations and cast ownership. Assert behavior against the captured inputs and declared schemas, independent of generated IDs and temporary paths. Report the failures before production changes.
2. **Preserve authored instructions and model inputs during step construction.** Reuse the workflow's authored step identity, expression resolver, source analysis producers and existing authored-step presentation. Carry the facts with the step instance before interpolation flattens the text. Use the distinct candidate and inspection cases to verify scope and data fidelity. Keep the engine generic by leaving source-specific fact formatting with review capabilities.
3. **Render each flat aggregate batch.** Extend the flat renderer and its section and assignment formatters. Group authored steps by definition within each workflow. Build one target-to-workflow assignment list and one checklist from the returned step instances. Append one JSON schema with shared named-output definitions, retaining each step's exact original validation contract. Continue using the existing flat ID mapper and named-output validators. Check both ordinary and aggregate execution for compatibility.
4. **Render corrections from the actual pending work.** Reuse the eligible batch that `flow_next` validates against before applying a submission, the next ready batch, and the existing step rejection reasons. For a same-conversation submission, compare the two batches by step instance ID. Report previously eligible steps that still need results or corrections. Render instructions for newly eligible work. Use the selected batch on both sides because other ready groups can have IDs before they are presented. Keep this comparison at the response boundary and preserve the existing scheduling, attempt and completion rules. Verify accepted, omitted and rejected siblings, newly eligible work, and corrected submission through the same run. A call that requests ready work without submitting results still receives its instructions.
5. **Show the generated fixture prompt and retry.** Use the real fixture and engine without inference. Compare with the reviewed preview for applicable workflows, input facts, ID coverage and named-output schemas. Verify `flow_next` accepts a correctly addressed submission and preserves existing recovery behavior. Report before/after prompt sizes as character counts. Live evaluation of associations, classifications and token use follows by separate request.
6. **Verify both health-check routes.** Run the existing health-check mode configuration, checker selection and unwritten-source gate integration tests. Confirm that `legacy` uses its existing checker and tool set, `workflow` exercises the repaired flow, and failure in either route retains its gate outcome rather than falling through to another checker. Keep the configured mode choices limited to `legacy` and `workflow`.
