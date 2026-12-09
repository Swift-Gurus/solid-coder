# scope-synthesize — Spec

## Purpose

Merges Phase C heuristic LOC and cohesion measurements into `scope-assessment.json` with the verdict, size, cohesion summary, and split candidates. The assessment is the public contract for consumers of validate-spec scope results.

## Inputs / Outputs

| Direction | Type     | Format        | Source / Destination |
|-----------|----------|---------------|----------------------|
| Input     | heuristic.json | matches `predict-loc-heuristic/output.schema.json` | `{OUTPUT_DIR}/heuristic.json` |
| Input     | cohesion.json | matches `cohesion-cluster/output.schema.json` | `{OUTPUT_DIR}/cohesion.json` |
| Output    | scope-assessment.json | matches `output.schema.json` (public contract) | `{OUTPUT_DIR}/scope-assessment.json` |

## Connects To

| Direction | Module | Relationship |
|-----------|--------|-------------|
| Wrapped by | `scope-synthesize-agent` | Haiku wrapper, script-invoker |
| Upstream | `predict-loc-heuristic` | Reads its output |
| Upstream | `cohesion-cluster` | Reads its output |
| Downstream | `validate-spec` | Phase 4 reads `scope-assessment.json` and turns it into Phase C findings |
| Downstream | `propose-split` | Uses the verdict, driver, and candidates to build a split plan |

## Key Design Decisions

- The script classifies size as COMPLIANT below 200 heuristic LOC, MINOR from 200 through 400, or SEVERE above 400.
- **Cohesion drives split decisions** — when both severities trip, cohesion wins because it tells you *where* to split, not just *that* you should.
- **`oversized_cohesive` is its own outcome** — a cohesive unit that's just large doesn't have a clean split. The verdict is `needs_split` with `driver: size`, but the split candidate is empty; the consumer (validate-spec) renders this as a different finding category for human review.
- **Estimated size bands per group** — divide heuristic LOC by group count and assign the band (tiny below 50, small from 50 through 149, medium from 150 through 299, large from 300).

## Gotchas

- Validate-spec waits for both measurements before invoking synthesis. A missing input file causes the script to exit with status 2.
- `scope-assessment.json` overwrites any previous run's output in the same directory — that's intentional.
- Update validate-spec and propose-split when changing the portions of the assessment schema they consume.
- Cohesion `group_count: 0` (empty spec) maps to verdict `compliant` — there's nothing to assess.
