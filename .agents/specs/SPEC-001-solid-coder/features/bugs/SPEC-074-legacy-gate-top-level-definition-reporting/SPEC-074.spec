---
number: SPEC-074
feature: legacy-gate-top-level-definition-reporting
type: bug
status: draft
parent: SPEC-001
blocked-by: []
blocking: []
---

# Legacy gate blocks prohibited top-level code without reporting the policy violation

## Description

The reported legacy write-gate review of a proposed Swift CLI entry point stopped without submitting findings, leaving the write blocked without an actionable policy violation. The intended policy prohibits file-scope constants/variables and executable statements like those in the supplied example; extending the findings schema to accept them as supported review units is not the desired resolution. Record this for later: the project is migrating to flow-engine, where the legacy tooling and submission failure may no longer apply, so reassess relevance before scheduling a fix. This draft does not block migration or establish that flow-engine has the same defect.

## Steps to Reproduce

1. Use the legacy source-health write gate with DRY review enabled for a Swift CLI project containing the Core dependencies referenced in `resources/proposed-main.swift`.
2. Propose that resource's contents as `Sources/CLI/main.swift`, without writing it to disk first.
3. In the reported reviewer session, codebase search finds existing types to inspect, but the reviewer reports no `Read` tool; it also identifies that `unit_kind` cannot represent the file-scope declarations.
4. Observe the reported outcome: the reviewer exits without calling `submit_batch_findings`, and the gate blocks the write because no review result exists.

This reproduction is based on the supplied incident account, not an independently replayed session. The original execution trace, effective tool inventory, model configuration, and project dependencies remain to be captured if the issue is resumed.

## Expected vs Actual

| | Behavior |
|---|---|
| Expected | The gate explicitly rejects prohibited file-scope constants/variables and executable statements, identifies their source locations, and returns an actionable policy finding. Entry-point code follows the approved type-based structure. |
| Actual | The reported write was blocked by an incomplete review, with no submitted policy finding. The tooling/schema failure does not demonstrate that the intended policy was enforced. |
| Review failure handling | A missing inspection capability or incomplete submission is reported separately from a measured code-policy violation. Supporting prohibited declarations in the findings schema is not the remedy. |

## Affected Component

- Legacy source-health gate: `mcp-server/health/hc_checker_factory.py` and `mcp-server/health/codex_runner_strategy.py`. The factory lists `Read`; the Codex strategy accepts but does not forward `allowed_tools`. This is an investigation lead, not proof of the failed session's effective capabilities.
- Legacy review instructions: `mcp-server/prompts/health-check/dry-search.md` requires inspecting relevant matches; `workflow.md` requires `submit_batch_findings` to complete the review.
- Findings contract: `references/review-output.schema.json` limits `unit_kind` to class, struct, enum, protocol, extension, actor, and function. It cannot represent the example's file-scope constants or executable statements, and must not be widened merely to treat those prohibited constructs as supported code.
- Related migration work: SPEC-070 (legacy entrypoint retirement) and SPEC-036 (bundled workflows). Before promoting this draft, determine whether the legacy path still exists and separately assess whether flow-engine needs equivalent policy enforcement. If migration removes the failing path, record that disposition rather than repairing retired infrastructure.
