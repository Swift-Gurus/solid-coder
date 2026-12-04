---
name: validate-spec-spec
description: Spec for the buildability validator skill — checks specs for vague terms, undefined types, and implicit contracts.
type: spec
---

# validate-spec — Spec

## Purpose

Validates that a spec is concrete enough to implement without ambiguity. Catches vague terms, undefined types, intent-described operations, implicit consumer contracts, and unverified external APIs.

## Inputs / Outputs

| Direction | Artifact | Format | Location |
|-----------|------|--------|----------|
| Input | Spec file | Markdown with YAML frontmatter | Configured spec file or a legacy Markdown spec |
| Input | Spec root override | `--specs-root` or `--root-folder`, resolved against the caller's working directory | Passed as `specs_root` to the parser |
| Input | Parent spec (if declared) | Markdown | Resolved by ID under the parser's returned `_specs_root` |
| Output | Validation report | Structured text with selected root and confirmed parent ID/title when applicable | Printed to stdout |

## Connects To

| Upstream | Relationship |
|----------|-------------|
| `skills/build-spec` | Invokes validate-spec in Phase 6 with `--batch` |
| Any spec file | Read-only input |

| Downstream | Relationship |
|------------|-------------|
| `predict-loc-heuristic-agent` | Phase 4 launches it (parallel) for the cheap LOC estimate |
| `predict-loc-skeleton-agent` | Phase 4 launches it (parallel) for the accurate LOC estimate via skeleton sketching |
| `cohesion-cluster-agent` | Phase 4 launches it (parallel) for split-seam detection |
| `scope-synthesize-agent` | Phase 4 launches it after the three above complete; produces `scope-assessment.json` |
| `propose-split-agent` | Phase 4.7 launches it only when `verdict == needs_split`; reads spec + scope-assessment, produces `split-plan.json` with full per-candidate breakdown and parent residue |

## Key Design Decisions

- **Read-only** — never modifies the spec. Reports findings, optionally asks the user to resolve them.
- **Two modes** — standalone (report only) and interactive (used by build-spec, asks user to resolve gaps). Mode determined by `--interactive` flag.
- **Type-aware structural checks** — required sections differ by spec type (feature vs bug vs epic). Don't flag missing bug sections on a feature spec.
- **Epic-specific buildability scan** — epics are intentionally high-level, so Phase 3 applies a different check set: vague scope, undefined subtasks (named but not scoped), missing success criteria, and ambiguous cross-subtask ownership. Standard checks (undefined types, consumer contracts, unverified APIs) are skipped for epics.
- **User story quality check (Phase 3-Standard)** — validates story format, flags acceptance criteria that are not independently verifiable (e.g. "works correctly"), and flags criteria that describe implementation rather than observable behavior.
- **Structural checks updated** — all specs require Diagrams (connection + flow, sequence if async/multi-actor). Features/subtasks require User Stories instead of Workflow. UI/Mockup section required when spec mentions screens, views, components, or user interaction — placeholder counts as a gap.
- **Question-per-finding** — in interactive mode, each finding becomes a focused question. Answers are returned to the caller (build-spec) for draft patching.
- **AC-architecture disconnect check (Phase 3.8)** — verifies that every behavioral AC traces to a specific architectural mechanism in Technical Requirements, and that every claimed architectural mechanism handles all interaction types shown in mockups. Catches specs where behavior is described but no architecture supports it, or where a "unified" mechanism doesn't actually cover all cases.
- **Phase 4 — Scope & Cohesion (multi-source)** — three measurement subagents run in parallel (heuristic / skeleton / cohesion), then `scope-synthesize-agent` merges them into `scope-assessment.json`. Skipped for `epic` and `bug` types, and for index-only features (has `## Subtasks` + no own TR/ACs). The synthesis is pure script logic — `max(heuristic, skeleton × multiplier)` for size, cohesion-driven splits when the seams are clear.

## Gotchas

- Don't invent requirements — only flag what's vague or missing in what's already written. The validator doesn't know what the spec *should* say.
- Follow Phase 1 in `SKILL.md` for root conflicts, files outside an inferred tree, and missing parents. Keep parent checks within the selected root. Parent context can answer gaps in the child spec.
- Vague term detection should be contextual — "handle errors" in a Description is vague, but "handle errors by returning Result<T, Error>" is concrete.
