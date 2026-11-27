# Testing conventions

These standing conventions supplement the repository root `AGENTS.md`. Migration status and unfinished work belong in handovers.

## Expectations belong to the owning feature

- Keep fixture sources and their expected results together under the owning feature's `testSupport/` tree. For example, `testSupport/flow-engine/rules/lsp/fixtures/fixture-1.swift` pairs with `testSupport/flow-engine/rules/lsp/expectations/fixture-1.json`.
- Preserve existing feature-local layouts, including multi-file fixture folders with a nearby expectation file. Keep expectation files outside the source scope supplied to the reviewing model.
- Keep one canonical JSON or YAML expectation mapping for each case. Reuse it across model profiles and execution modes when the expected behavior is the same. Use formats supported by the shared loader; extend that loader centrally when another format is needed.
- Live review invocations use runner arguments for mode, model profile, workflow(s), fixture and expectation path. Do not introduce scenario manifests or duplicate expected classifications, counts, severity, or evidence requirements in test classes.
- Model responses are actual results, not automatic replacements for expected results. Investigate mismatches before changing the expectation or prompt.

## Live health-check tests

- Reuse `SolidGateOnWriteE2ELiveBase` for the live health-check gate and selected-workflow debugging. Model profile, legacy/workflow mode, fixture/project, workflow selection and expectation references are parameters. Flow-engine live review execution always uses the existing aggregate wrapper; do not add per-mode subclasses or granular live suites.
- Default live coverage exercises the full legacy health-check/write gate and full aggregate flow-engine gate. Individual workflow runs are explicit debugging invocations of the same runner.
- Each default gate case submits exactly one prospective write and invokes the pre-write hook once. Supporting fixture files remain project context; do not expand them into additional write requests. The two fixtures across legacy and aggregate modes make four hook invocations in total.
- A different rule, fixture, model, or expected classification does not justify a separate live-test class or execution method. Express those differences through case data and shared assertions using existing parsers and typed models.
- Shared assertions cover classification records, metrics, reasoning/evidence, event ordering, record correlation, and source grounding as needed. Do not dispatch to rule-specific assertion subclasses or hardcode fixture facts in the runner.
- Keep genuinely different integration boundaries, such as MCP startup and stop-hook enforcement, separate from the health-check runner. These are not additional rule-review suites.
- Every live case reports token usage, model turns, elapsed time, and artifact locations on success and failure. Report unavailable capture explicitly.
- These live-runner conventions do not require ordinary offline unit or regression tests to share one test class.
