---
number: SPEC-001
feature: implement
status: done
blocked-by: [SPEC-002, SPEC-003, SPEC-004]
blocking: []
---

# /implement — Spec-to-Code Orchestrator

## Purpose

Top-level orchestrator that takes a feature spec file and coordinates sub-skills to architect, validate, synthesize, implement, and review — all in one command. Does not write code itself.

## Inputs / Outputs

| Direction | What | Format | Location |
|-----------|------|--------|----------|
| Input | Feature spec | Markdown with YAML frontmatter (`number` field required) | User-provided path |
| Input | Spec root override | Absolute directory after `--specs-root` | Passed to the spec parser and plan agent |
| Output | Spec copy for implementation validation | Same contents as the original | `{OUTPUT_ROOT}/spec.spec` |
| Output | Architecture decomposition | JSON | `{OUTPUT_ROOT}/arch.json` |
| Output | Codebase validation | JSON | `{OUTPUT_ROOT}/validation.json` |
| Output | Implementation plan | JSON | `{OUTPUT_ROOT}/implementation-plan.json` |
| Output | Source files | Swift | Created/modified by code-agent |
| Output | Orchestrator log | JSON | `{OUTPUT_ROOT}/implement-log.json` |

The plan agent receives the original spec path and the same optional spec root.

## Flow

```
spec file → Phase 1: /plan → arch.json
                                 ↓
           Phase 2: /validate-plan → validation.json
                                 ↓
           Phase 3: /synthesize-implementation → implementation-plan.json
                                 ↓
           Phase 4: code-agent × N chunks (sequential) → source files
                                 ↓
           Phase 4.5: /validate-implementation → user screenshots + feedback
                      ↓ approved        ↓ has_fixes
                      ↓           code-agent fixes → re-validate
                      ↓                ↓
           Phase 5: /refactor changes --since {OUTPUT_ROOT} --iterations 1 → safety review
```

## Connects To

| Skill/Agent | Phase | Relationship |
|-------------|-------|-------------|
| `mcp__plugin_solid-coder_specs__parse_spec` | 0 | Validates spec frontmatter |
| `solid-coder:plan` | 1 | Produces `arch.json` |
| `solid-coder:validate-implementation` | 4.5 | User checkpoint — collects screenshots/feedback, gates refactor |
| `solid-coder:validate-plan` | 2 | Produces `validation.json` |
| `solid-coder:synthesize-implementation` | 3 | Produces `implementation-plan.json` |
| `code-agent` | 4 | Executes plan items, writes source files |
| `solid-coder:refactor` | 5 | Reviews implemented code against principles |

## Design Decisions

- **Orchestrator never reads phase outputs** — only passes file paths between phases. This keeps the orchestrator thin and decoupled from schema changes.
- **No loopback** — the synthesizer reconciles arch/validation conflicts. The orchestrator is strictly sequential.
- **No short-circuit** — even when `plan_items[]` is empty (all reuse), all phases run. This keeps the orchestrator simple and predictable. Short-circuiting is a future improvement.
- **Feature branch** — Phase 4 creates a branch named after the spec when run on the default branch; the code agent only commits.
- **Phase 5 defaults to 1 iteration** — safety review runs by default. Use `--iterations 0` to skip. It reviews everything committed since the marker saved before coding.
- **Logging is opt-in** — per-phase timestamps and `implement-log.json` only written when `--verbose` is passed. Default: off.
- **One code-agent per chunk** — each chunk file gets its own code-agent Task call, run sequentially. Fresh context per chunk prevents context accumulation across foundations → implementations → tests → ui-tests.
- **Partial failure preserved** — if a code-agent fails on a chunk, completed chunks are kept. No rollback.

## Gotchas

- Input MUST be a spec file with frontmatter — inline prompts are not accepted.
- The `number` field in frontmatter is used for the `OUTPUT_ROOT` directory name.
- Phase 5 violations are informational, not blocking — the implementation is considered complete.
- `implement-log.json` is only written when `--verbose` is used.
