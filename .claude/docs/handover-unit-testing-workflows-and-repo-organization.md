# Unit-testing workflows and repository organization handover

## Resume marker — 2026-10-26

**Paused for repository organization. TEST-1 is mostly reviewed, but not closed out.** All six split workflows exist; their presence does not mean the detailed simplification and fixture review is complete for TEST-2 through TEST-6.

- Last completed review: fixture 14's location description was added and its focused live test passed. Fixtures 15 and 16 had already passed.
- Last open discussion: fixture 9's immutable `RequestOptions.shared` value and whether it should count as singleton use. Its expectation has not been changed.
- Remaining TEST-1 follow-up: reconcile fixture 5 versus fixture 13's immutable-singleton shared-state flags, resolve fixture 9, and reconcile the lifecycle paragraph noted below. Validate the agreed final workflow/expectations before declaring TEST-1 complete.
- Repository organization: runtime and test moves are applied and non-live checks pass; see `repository-organization-plan.md` for verification. The later search-fixture decision uses root-level `testSupport/shared/search-codebase/` without an exclusion override. Root `AGENTS.md` defines the new support convention; the unit-testing paths listed below remain their current locations. Workflow prompts, classifications, scoring, and expectations were preserved.
- After organization: resume TEST-1 at fixture 9, finish the remaining agreement/validation, then continue the detailed review of TEST-2 through TEST-6 one rule at a time. Do not restart the already accepted fixture reviews or silently change prompts during moves.

## Related specs

- [SPEC-055 — Count-Based Bundled Rule Workflow Migration](../../.agents/specs/SPEC-001-solid-coder/features/SPEC-036-bundled-solid-workflows/subtasks/SPEC-055-count-based-rule-workflow-migration/SPEC-055.spec) is the closest owning migration spec; the live harness references it. It is marked `done`, but its Unit Testing checkpoint describes the earlier single `classify_test_observations` step. That checkpoint does not describe or close out this later split-workflow refinement.
- [SPEC-039 — Executable Rule Workflows and Review Policy](../../.agents/specs/SPEC-001-solid-coder/features/SPEC-036-bundled-solid-workflows/subtasks/SPEC-039-executable-rule-workflows-and-review-policy/SPEC-039.spec) defines the public workflow packaging and file-scoped review contract, and is also referenced by the harness.
- [SPEC-024 — Unit Testing Fixtures and Expectations](../../.agents/specs/SPEC-001-solid-coder/features/SPEC-013-principle-review-test-harness/subtasks/SPEC-024-unit-testing-fixtures/SPEC-024.spec) is the older fixture spec, currently marked `draft`; its paths predate the newly agreed organization rules.

No separate spec specifically recording this latest TEST-1 prompt/fixture refinement was found in the spec search. This handover is the explicit continuation checkpoint. Spec contents/statuses have not been changed; reconcile them separately when resuming the workflow work.

## Current priority

The user paused detailed fixture review to organize the repository. Root `AGENTS.md` records the organization rules. This handover and the rules are documentation only; fixture and runtime moves have not been performed.

Group runtime files by responsibility, using common prefixes to identify candidates and nested folders for meaningful subdivisions (for example subprocess, stdio incoming/outgoing, and tool registration/formatting/store). Do not move files solely because they share a generic suffix.

Public workflows must remain self-contained. Tests supply fixtures to the public workflows; workflows must not depend on the tests. Inspect distribution configuration and its actual contents rather than assuming ignored files are excluded from shipping.

## Workflow implementation

- Parent: `workflows/review/rules/unit-testing/workflow.yaml`.
- Children: `test-1/workflow.yaml` through `test-6/workflow.yaml` beneath the parent directory.
- Classifications use inline schemas with model reasoning and source evidence. YAML tools derive scores. Do not add bespoke Python classification functions.
- TEST-1 classifies test type (UNIT, INTEGRATION, UI, UNKNOWN, plus performance boolean) and shared state (`has_shared_state`, `uses_singleton`, `properties_not_reset`).
- `classify_test_dependencies` was removed by user request.
- TEST-1 scores matching records using `distinct_count(location)`. Shared state, singleton usage, or a nonempty unreset-property array can trigger the metric.
- Model reasoning/evidence should be retained in assessment output, including for empty classification arrays. Counting mechanics belong in `derivation`.
- The user strongly rejects prompt bloat. Show mismatches and discuss them before modifying prompts or expectations. Do not document additional detection edge cases without review.

## Current fixture locations to consolidate

- Fixtures 2–16: `tests/workflows/review/rules/unit-testing/fixtures/` (some are nested multi-file cases).
- Baseline fixture 1: `tests/testing/unit/swift/fixtures/fixture-1.swift`.
- Baseline expectation: `tests/testing/unit/swift/expectations/fixture-1.json`.
- Organization correction: tests mirror production paths, and fixtures/mocks local to an area belong in separate folders near those tests. For workflow-owned cases, the corresponding area is `tests/workflows/review/rules/unit-testing/fixtures/`. Use `tests/fixtures/` only for fixtures genuinely shared across test areas. Inventory consumers before selecting each destination; do not move all cases into the shared directory by default. Preserve neutral names and nested cases.
- Live harness: `tests/workflows/support/unit_testing_validation_e2e_live_base.py`.
- Live entry points: `tests/workflows/review/rules/unit-testing/test_unit_testing_validation_live.py`.
- Deterministic workflow tests: `tests/workflows/review/rules/unit-testing/test_unit_testing_validation_flow.py`.
- Search all consumers before moving fixture 1 or other cases; do not assume the focused live harness is the only consumer.

## TEST-1 fixture review status

| Fixture | Current status |
| --- | --- |
| 1 | Expected shared state true, singleton false, unreset properties `["sharedResult"]`; matches captured output. |
| 4 | Expected shared state true, singleton false, unreset properties `["retainedSuites"]`; user accepted the model's root-property identification. Preserve full property paths when returned; do not normalize to their last component. |
| 5 | Production singleton. Current expectation and latest captured output both say shared state true, singleton true, no unreset suite properties. This is inconsistent with the accepted immutable-state interpretation in fixture 13; discussed as a follow-up, not approved for change. |
| 6 | User approved unreset properties `["receipt"]`; expectation updated. Shared state true, singleton false. |
| 7 | Immutable static samples and reset instance property. User approved compliant expectation; updated to false/false/empty, score 0. |
| 8 | Fresh Swift Testing suite initialization; compliant. User accepted. |
| 9 | Unresolved failure, and the last fixture being discussed before repository organization. Current expectation: shared state true, singleton false, empty properties, score 2. Captured model: shared state false, singleton true, empty properties, score 2. Immutable `RequestOptions.shared` is a struct value; the tests do not access `Registry.shared`. Decide singleton semantics and correct the stale shared-state expectation with the user. No change approved/applied yet. |
| 10 | Local stateless helper and failure policy; compliant. User accepted. |
| 11 | Stateless standalone test; compliant. Removed the requirement for an empty state array so an evidenced compliant record is accepted. User noted this is a classification fixture, not meaningful production coverage. |
| 12 | XCTest instance property; compliant. User accepted. |
| 13 | Immutable test-defined singleton. User approved shared state false, singleton true, empty properties, score 1; expectation updated. |
| 14 | Unit/integration/UI/performance classifications. Latest live rerun passed after adding a location description to the test-type schema. See below. |
| 15, 16 | Added to inspect mutable reference objects held by instance `let` properties, directly and through a struct. Both expect compliant and passed live. Fixture 16 initially still contained a static property; it was corrected and rerun successfully. |

Fixtures 2 and 3 were earlier naming/support-placement cases, outside the focused TEST-1 sequence. The nested separate-support case should flag TEST-4 mock-only assertions without TEST-2 inline support placement. Do not lose that coverage during moves.

## Fixture 14 location fix

The model originally returned approximate file/line strings. Its labels were correct, but UI/performance locations mapped to the wrong tests.

User approved this addition specifically to `classify_test_type.outputs.tests.items.properties.location`:

```yaml
description: Qualified name of the test function or method being classified.
```

The engine preserves JSON-schema descriptions in the model prompt. No engine change was necessary. The shared-state location schema was not given this description.

Latest fixture-14 live run: `20261026T131208Z-50aa40b5`. It returned the two standalone function names and the two qualified `CheckoutTests` method names. Expected UNIT, INTEGRATION, UI, UNIT+performance labels matched; TEST-1 scored 0 COMPLIANT. The unittest passed. The run encountered two MCP run-management errors before recovery; do not describe its protocol as error-free.

Longer-term proposal, not implemented: MCP supplies declaration IDs and resolves source spans. Keep classification subjects, evidence locations, and the unit counted by scoring distinct. Shared-state counting granularity remains a design question; do not silently change it during cleanup.

## Evidence and validation

- Historical batch report: `.solid-coder/.artifacts/test/codex/e2e/review/unit-testing-approved-test1/results.json`. Preserve it as an as-run record; its expectations predate review corrections.
- Per-fixture captured runs: `.solid-coder/.artifacts/test/codex/e2e/review/unit-testing-fixture-N/<run>/flow-run/`. Inspect `events.jsonl` for raw model outputs and `results/review/result.json` for scores/evidence/derivation.
- Fixtures 15 and 16 passed in runs `20261026T005213Z-d1c1ee76` and `20261026T005454Z-7ef75dae` respectively.
- Most other captured classifications predate the latest prompt. Matching amended expectations against saved outputs is not a new live pass.
- A real Apple XCTest lifecycle experiment at `tests/temp/xctest-lifecycle/main.swift` ran two methods through `defaultTestSuite`; each had a different test-case UUID and ledger UUID and started at total zero. Two tests passed. The executable was `/tmp/xctest-instance-lifecycle-check`. This is a temporary diagnostic, not a public asset.
- Swift Testing permits standalone `@Test` functions. `@Suite` itself is optional for containing types. These were checked against Apple documentation during review.

Focused live command (requires configured model credentials/network access):

```sh
PYTHONPATH=tests:tests/harness:mcp-server .venv/bin/python -m unittest workflows.review.rules.unit-testing.test_unit_testing_validation_live.TestCodexUnitTestingValidationLive.test_unit_integration_ui_and_performance_types_are_classified
```

Focused deterministic check:

```sh
PYTHONPATH=tests:tests/harness:mcp-server .venv/bin/python -m unittest workflows.review.rules.unit-testing.test_unit_testing_validation_flow.TestUnitTestingValidationFlow.test_test_type_is_available_before_state_classification
```

## Cautions for resuming

- The current TEST-1 file contains a paragraph explaining framework instance lifecycles. Earlier in this chat the user requested removing lifecycle/grouping prose; that paragraph appeared again later without a recorded edit in this chat. Preserve current work during repository moves, but reconcile this wording with the user before claiming all prompt text is approved.
- The checkout contains substantial staged and unstaged migration work, including metric assessment handling. Inspect status before changing anything; do not reset or stage unrelated files.
- Verify writes on disk. An earlier multi-file edit appeared successful but fixture 16 later still contained its static declaration.
- `.solid-coder/config.toml` excludes `tests/**` from the write health-check gate. Git-ignored `.solid-coder/.artifacts/` is not necessarily excluded from that gate. Git ignore, hook exclusion, and distribution exclusion are separate mechanisms.
- Do not resume broad prompt expansion or new fixture generation as part of organization. First establish canonical fixture locations, update consumers, and validate that public assets load independently of development paths.
