---
name: scope-synthesize
description: Merge heuristic.json and cohesion.json into scope-assessment.json with a verdict and split candidates. Internal skill invoked by validate-spec Phase C after both measurements succeed.
argument-hint: <output-dir>
allowed-tools: Bash
user-invocable: false
---

# Scope Synthesize

## Input

- OUTPUT_DIR: `$ARGUMENTS[0]` — directory containing both `heuristic.json` and `cohesion.json`. The synthesis writes `scope-assessment.json` to the same directory.
- SKILL_ROOT: `${CLAUDE_PLUGIN_ROOT}/skills/scope-synthesize`

## Workflow

- [ ] 1.1 Run the synthesis script:
    ```bash
    sh {SKILL_ROOT}/../../mcp-server/runtime/run-python.sh {SKILL_ROOT}/scripts/synthesize-scope.py {OUTPUT_DIR}
    ```
- [ ] 1.2 If the script exits non-zero, fail with the script's error message.
- [ ] 1.3 Report the verdict (`compliant` / `advisory` / `needs_split`), heuristic LOC and size severity, cohesion group count, and split-recommendation summary from `{OUTPUT_DIR}/scope-assessment.json`.

## Output

`{OUTPUT_DIR}/scope-assessment.json` matching `output.schema.json`. The `size` object contains `heuristic_loc` and `severity`. Validate-spec reads the assessment to emit Phase C findings, and propose-split uses it to build a split plan when the verdict is `needs_split`.

## Constraints

- Keep both input files read-only.
- Use the script's assessment as written.
