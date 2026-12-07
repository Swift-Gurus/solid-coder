---
name: refactor
description: Run refactor using SOLID principles. First conducts review of the code, then generates a holistic cross-principle fix plan, then implements it.
argument-hint: "[changes|folder|file|files|buffer] [target] [--iterations N] [--verbose] [--review-only] [--output-root <path>] [--base <ref>] [--since <dir>]"
allowed-tools: Read, Glob, Bash, Write, Edit, Skill, mcp__plugin_solid-coder_pipeline__get_output_path
tools: Read, Glob, Bash, Write, Edit, Skill, mcp__plugin_solid-coder_pipeline__get_output_path
user-invocable: true
---

# Refactor Review Orchestrator

## Input
- RULES_PATH: ${CLAUDE_PLUGIN_ROOT}/references
- OUTPUT_ROOT: `~/.solid-coder/{project-slug}/refactor-<YYYYMMDDhhmmss>` — call `mcp__plugin_solid-coder_pipeline__get_output_path` with `{operation: "refactor"}` unless `--output-root <path>` is provided
- MAX_ITERATIONS: 2
- ITERATION: 1 (counter)
- VERBOSE: false
- REVIEW_ONLY: false (stops after Phase 6 synthesize — no implementation, no iteration)

## Timing (verbose only)

When VERBOSE is enabled, capture timestamps at phase boundaries using `date -u +%Y-%m-%dT%H:%M:%SZ` and include them in `refactor-log.json` as the `phase_timings` object. When VERBOSE is off, skip all timestamp captures and omit `phase_timings` from logs.

## Phase 1: Discover Principles
- [ ] 1.1 Parse $ARGUMENTS: extract `--iterations N` if present set MAX_ITERATIONS, else default MAX_ITERATIONS to 2. Extract `--verbose` flag → set VERBOSE. Extract `--review-only` flag → set REVIEW_ONLY. Extract `--output-root <path>` if present → override OUTPUT_ROOT. Extract `--base <ref>` if present → set BASE and remove it from the input forwarded in Phase 2. Extract `--since <dir>` if present → set SINCE and remove it from the input forwarded in Phase 2.
- [ ] 1.2 Call `mcp__plugin_solid-coder_docs__discover_principles`. Extract `all_candidate_tags` and the full principle list.

## Phase 2: Prepare Input (wait for phase 1)
- [ ] 2.1 Prepare a Task call:
  - subagent_type: `solid-coder:prepare-review-input-agent`
  - prompt:
   ```
    input: $ARGUMENTS
    base: {BASE, only if --base was given}
    since: {SINCE, only if --since was given}
    output_root: {OUTPUT_ROOT}/{ITERATION}
    candidate_tags: {all_candidate_tags from Phase 1}
    ```
- [ ] 2.2 Launch Task
- [ ] 2.3 From the Task result, extract the output path (review-input.json location in {OUTPUT_ROOT}/{ITERATION}/prepare)
  - If the Task failed, stop and report the error
- [ ] 2.4 Read `{OUTPUT_ROOT}/{ITERATION}/prepare/review-input.json` → extract `matched_tags[]` as comma-separated string. Store as MATCHED_TAGS. If empty or missing, set MATCHED_TAGS to empty string.

## Phase 3: Filter Principles & Launch Reviews (wait for phase 2)

- [ ] 3.0 If VERBOSE: capture timestamp → store as `time_prepare_end` AND `time_review_start`
- [ ] 3.1 Call `mcp__plugin_solid-coder_docs__discover_principles` with `matched_tags: MATCHED_TAGS` and `profile: "review"`.
- [ ] 3.2 Use `active_principles` from the result — these are the principles to review
- [ ] 3.3 For EACH active principle, prepare a Task call:
    - subagent_type: `solid-coder:apply-principle-review-agent`
    - prompt:
      ```
      principle: {NAME}
      review-input: {OUTPUT_ROOT}/{ITERATION}/prepare/review-input.json
      rules-path: {RULES_PATH}
      principle-folder: {FOLDER from discovery output}
      output-path: {OUTPUT_ROOT}/{ITERATION}/rules/{NAME}
      ```
- [ ] 3.4 Launch ALL Tasks in a SINGLE message (multiple Task tool calls for parallel execution). Do NOT run in background — all agents must run in foreground to avoid permission issues.
- [ ] 3.5 Wait for all to complete

## Phase 4: Collect Results
- [ ] 4.1 Call `mcp__plugin_solid-coder_pipeline__collect_review_results` with `output_root: {OUTPUT_ROOT}/{ITERATION}`.
- [ ] 4.2 Print the returned `summary` table (principle, severity, findings).
- [ ] 4.3 Based on `verdict`:
  - `ALL_COMPLIANT` or `MINOR_ONLY` → write `{OUTPUT_ROOT}/{ITERATION}/refactor-log.json` (`status`, `minor_findings`, `phase_timings` if VERBOSE). STOP.
  - `HAS_SEVERE` → continue to Phase 5.

## Phase 5: Validate Findings (wait for phase 4)
- [ ] 5.0 If VERBOSE: capture timestamp → store as `time_review_end` AND `time_validate_start`
- [ ] 5.1 Prepare a Task call:
  - subagent_type: `solid-coder:validate-findings-agent`
  - prompt:
    ```
    output-root: {OUTPUT_ROOT}/{ITERATION}
    ```
- [ ] 5.2 Launch Task
- [ ] 5.3 Report validated output paths from `{OUTPUT_ROOT}/{ITERATION}/by-file/`

## Phase 6: Holistic Fix Planning (wait for phase 5)

- [ ] 6.0 If VERBOSE: capture timestamp → store as `time_validate_end` AND `time_synthesize_start`
- [ ] 6.1 Prepare a Task call:
  - subagent_type: `solid-coder:synthesize-fixes-agent`
  - prompt:
    ```
    output-root: {OUTPUT_ROOT}/{ITERATION}
    rules-path: {RULES_PATH}
    matched-tags: {MATCHED_TAGS}
    ```
- [ ] 6.2 Launch Task
- [ ] 6.3 Report synthesized plan paths from `{OUTPUT_ROOT}/{ITERATION}/synthesized/`
- [ ] 6.4 If REVIEW_ONLY: write `{OUTPUT_ROOT}/{ITERATION}/refactor-log.json` with `status: "review_only"`, include synthesized plan file list. If VERBOSE: capture timestamp as `time_synthesize_end` and include `phase_timings`. STOP — do not proceed to Phase 7 or 8.

## Phase 7: Implement from Plans (wait for phase 6)

- [ ] 7.0 If VERBOSE: capture timestamp → store as `time_synthesize_end` AND `time_implement_start`
- [ ] 7.1 Prepare a Task call:
    - subagent_type: `solid-coder:code-agent`
    - prompt:
      ```
      mode: refactor
      plans-dir: {OUTPUT_ROOT}/{ITERATION}/synthesized
      output-root: {OUTPUT_ROOT}/{ITERATION}
      matched-tags: {MATCHED_TAGS}
      ```
- [ ] 7.2 Launch Task and wait for completion
- [ ] 7.3 From the Task result, extract the list of files created and modified per plan
- [ ] 7.4 For EACH plan that was implemented, write `{OUTPUT_ROOT}/{ITERATION}/implement/{base-filename}.refactor-log.json`:
  - `base-filename`: derived from the plan JSON filename (e.g., `MyClass` from `MyClass.plan.json`)
  - `file_path`: the target file from the plan JSON's `file_path` field
  - Classify files touched by the implement agent:
    - `files_created`: files that did not exist before implementation (new types, protocols, extracted classes)
    - `files_modified`: pre-existing files changed as side effects (e.g., call site updates) — excludes the target `file_path`
  - Schema:
    ```json
    {
      "file_path": "<target file from plan JSON>",
      "status": "changes_applied | all_compliant",
      "files_created": [],
      "files_modified": [],
      "summary": "<brief description>"
    }
    ```
  - If no changes were needed, set `status: "all_compliant"` and both arrays to `[]`
- [ ] 7.5 Collect all refactor logs from `{OUTPUT_ROOT}/{ITERATION}/implement/*.refactor-log.json`
- [ ] 7.6 If all files were skipped (all compliant), write summary to `{OUTPUT_ROOT}/{ITERATION}/refactor-log.json` and stop
- [ ] 7.7 Write combined Refactor Log — `{OUTPUT_ROOT}/{ITERATION}/refactor-log.json` with summary of all per-file logs:
  ```json
  {
    "iteration": "<ITERATION>",
    "status": "changes_applied | all_compliant",
    "...": "rest of existing fields"
  }
  ```
  If VERBOSE: capture timestamp as `time_implement_end` and include `phase_timings` in the log.
- [ ] 7.8 Collect changed file list for next iteration:
  - From the refactor logs collected in 7.5, collect:
    - Each log's `file_path` (the plan target)
    - Each log's `files_created[]` entries (new types, protocols, extracted classes)
  - Store as CHANGED_FILES (used in Phase 8) — excludes `files_modified[]` (call site side effects don't need re-review)
  - If inside a git repo (`git rev-parse --is-inside-work-tree`): run `git status --porcelain -- <CHANGED_FILES + all files_modified entries>`. If any file is listed, STOP and report "refactor round left uncommitted files: {list}".
- [ ] 7.9 Go to Phase 8

## Phase 8: Iteration loop
- [ ] 8.1 Increment ITERATION counter. If ITERATION > MAX_ITERATIONS provide summary and stop
- [ ] 8.2 Prepare a Task call with `files` to re-review only files modified in the previous iteration:
    - subagent_type: `solid-coder:prepare-review-input-agent`
    - prompt:
   ```
    input: "files" {CHANGED_FILES as space-separated paths}
    output_root: {OUTPUT_ROOT}/{ITERATION}
    candidate_tags: {all_candidate_tags from Phase 1}
    ```
- [ ] 8.3 Launch Task
- [ ] 8.4 From the Task result, extract the output path (review-input.json location in {OUTPUT_ROOT}/{ITERATION}/prepare)
    - If the Task failed, stop and report the error
- [ ] 8.5 If VERBOSE: capture timestamp → store as `time_prepare_start` AND `time_prepare_end`. Go to 3.1


## Constraints

- Do NOT invent principles — only run reviews for folders that have review/instructions.md
- Launch ALL reviews in parallel for maximum throughput
- Each review agent is independent — no shared state between principles
- Do NOT auto-resolve issues: if anything fails, report the error
- Do NOT build the project.
- DO NOT Deviate from the instructions, Follow them thoroughly.
- ALL Task calls must run in foreground (never `run_in_background: true`) — background agents hit permission prompts silently and stall.
