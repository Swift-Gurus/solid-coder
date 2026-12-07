---
name: code
description: Write SOLID-compliant code with principle rules loaded as constraints. Takes a prompt, a spec file, or both.
argument-hint: [file|prompt]
allowed-tools: Read, Grep, Glob, Write, Edit, Skill, Bash, mcp__plugin_solid-coder_docs__load_rules, mcp__plugin_solid-coder_docs__load_pattern, mcp__plugin_solid-coder_docs__get_candidate_tags, mcp__plugin_solid-coder_docs__load_fix_for_violation, mcp__plugin_solid-coder_pipeline__search_codebase
user-invocable: true
---

# Coding Skill

Write or modify code with SOLID principle rules loaded as active constraints. The rules define what constitutes a violation — this skill knows how to write code that doesn't violate.

## Input
- MODE: $ARGUMENTS[0] — one of `refactor`, `implement`, or `code`
- Arguments per mode:
  - `refactor`: PLANS_DIR = $ARGUMENTS[1] (directory containing `.plan.json` files), OUTPUT_ROOT = $ARGUMENTS[2]
  - `implement`: PLAN_DIR = $ARGUMENTS[1] (directory containing chunk files: `01-plan.json`, `02-plan.json`, etc.)
  - `code`: PROMPT = $ARGUMENTS[1..] (spec file path, inline prompt, or both)

## Phase 1: Load Context

Read MODE and load context for that mode.

### Mode: refactor

- [ ] 1.1 Glob `{PLANS_DIR}/*.plan.json` to discover all plan files → PLAN_FILES list
- [ ] 1.2 Read each plan JSON — each has `file_path` + `actions[]`
- [ ] 1.3 For each plan: read `file_path` as the target source file
- [ ] 1.4 Iterate actions in order (respecting `depends_on`). For each action: use `todo_items` as implementation steps, `suggested_fix` as reference code, `resolves` for traceability

### Mode: implement

- [ ] 1.1 Glob `{PLAN_DIR}/*.json` and sort alphabetically → CHUNK_FILES list
- [ ] 1.2 Read the first chunk file to extract `matched_tags[]` — store as TAGS for Phase 2 principle discovery
- [ ] 1.3 Note top-level `acceptance_criteria[]` for cross-cutting verification in Phase 4
- [ ] 1.4 Continue to Phase 2 to load rules before writing any code

After Phase 2, process each chunk in CHUNK_FILES sequentially in Phase 3:
- For each chunk file, read it, then for each plan item in the chunk:
  - **Design references**: if the item has `design_references[]` with `type: "file"`, Read the screenshot file now. Study layout, spacing, colors, element sizes, and composition before writing code. For `type: "inline"`, read the embedded content as layout/structure reference.
  - **Code**: use `directive` as the instruction, `action` + `file` as the target, `acceptance_criteria` as verification checklist
  - **Tests**: for `test_cases[]`, implement each test case exactly as described. Each entry has `type` (unit/ui/integration) and `description` with `given`/`when`/`expect`. Do not invent additional tests, do not skip any.

### Mode: code (default if omitted)

- [ ] 1.1 If PROMPT contains a path to a spec/markdown file → read it as requirements
- [ ] 1.2 Treat any remaining text as the prompt (what to build)
- [ ] 1.3 Continue to Phase 2 — do not start writing code until rules are loaded

## Phase 2: Discover & Load Rules

- [ ] 2.1 Determine matched tags by mode:

  **implement** mode: use TAGS from Phase 1.2

  **refactor** mode: call `mcp__plugin_solid-coder_docs__get_candidate_tags()`, then scan source files for imports/patterns matching the returned tags

  **code** mode (default): no tags (load all principles)

- [ ] 2.2 Call `mcp__plugin_solid-coder_docs__load_rules` with `mode: "code"` and `matched_tags: [tags from 2.1]` (omit matched_tags if no tags). Apply the returned rules throughout Phase 3.

## Phase 3: Write Code
Apply every constraint from the Phase 2 summary to every line of code. Do NOT defer to the self-check — violations must be prevented, not detected after the fact.

### Steps

- [ ] 3.1 For each plan item (in dependency order), 
  - [ ] 3.1.1 - summarize your idea what you are going to implement based on `directive` and `acceptance_criteria`. Print it out
  - [ ] 3.1.2 - validate your idea using loaded rules, if it violates, redesign approach by repeating 3.1.1 and 3.1.2 until it doesn't violate
  - [ ] 3.1.3 - write code following your polished idea
  - [ ] 3.1.4 - validate your code using loaded rules, if it violates repeat from 3.1.1 by choosing different approach. Apply 3.2 and 3.3 to this item's files now, so their changes are part of the item's commit
  - [ ] 3.1.5 - summarize what was done, what violations where found, how they were resolved
  - [ ] 3.1.6 - commit the item. Commit unit: each plan item in `implement` mode, each plan file in `refactor` mode, each coherent change in `code` mode.
    - Run the self-check (the per-file parts of Phase 4) on this item's files first
    - Commit only when the item is green — never commit a red TDD test
    - Stage only this item's files: `git add <paths>`. Never `git add -A`; never stage unrelated pre-existing changes
    - If a hook rejects the commit: read the hook output, fix the cause (including pre-existing failures — "pre-existing" is no excuse), re-stage, and commit again
    - If the same item still cannot be committed after 3 attempts, stop and report the hook output, the item, and what you tried
    - Record the commit (short SHA + subject) for Phase 6
- [ ] 3.2 For each plan item with `design_references` (within 3.1.4, before its commit): re-read the design screenshots and verify your code matches the layout, spacing, colors, and element sizes before moving to the next item.

- [ ] 3.3 (within 3.1.4, before the item's commit) After creating or extracting any new type, static function, helpers, use skill **solid-coder:create-type** on the file(s) to enforce naming conventions, file organization, and `/** solid-... */` frontmatter. Pass `--spec {spec_number}` if `spec_number` is present in the loaded plan.

## Phase 4: Self-Check

After writing all code, verify your output against every loaded rule (the per-file parts already ran before each commit in 3.1.6; fixes found here are committed the same way):

- [ ] 4.1 For every file you created or modified, run through each loaded `rule.md`'s metrics against your code
- [ ] 4.2 If any metric crosses a severity threshold into SEVERE, fix it inline
- [ ] 4.3 If a fix introduces logic governed by a principle you haven't loaded yet, load that `rule.md` and check again
- [ ] 4.4 Repeat until all loaded rules read COMPLIANT or MINOR on your output
- [ ] 4.5 **Design reference compliance** — for each plan item that had `design_references`, verify the implemented code matches the provided designs. For `type: "file"` references, read the file (screenshots, mockups, schemas). For `type: "inline"` references, use the embedded content (mermaid diagrams, ASCII mockups). Check layout structure, component hierarchy, spacing, naming, and behavior match the design. If any mismatch is found, fix it inline.
  - [ ] 4.5.1 Verify paddings are matched 
  - [ ] 4.5.2 Verity colors are matched
  - [ ] 4.5.3 Verify positions of elements and their sized are matched
  - [ ] 4.5.4 Verify composition of elements is matched
  - [ ] 4.5.5 Verify no text or element is clipped or overflows its container
  - [ ] 4.5.6 Verify all elements visible in the design are present in the implementation — nothing is missing
- [ ] 4.6 **Per-item acceptance criteria** — for each plan item that had `acceptance_criteria`, verify the implemented code satisfies every criterion. If any is not met, fix it inline.
- [ ] 4.7 **Cross-cutting acceptance criteria** — if the implementation plan had top-level `acceptance_criteria[]`, verify each one is satisfied across the full set of files created/modified. If any is not met, fix it inline.
Do NOT spawn another agent. Do NOT produce intermediate artifacts. Fix problems in place.

## Phase 5: Final Verification

This phase covers UI tests and the final state. Fixes found here are committed the same way as in 3.1.6.

Use `mcp__plugin_solid-coder_apple-build__test` and `__get_test_failures`. Always pass `project_path: CURRENT_PROJECT`.

- [ ] 5.1 **UI tests (component)** — call `mcp__plugin_solid-coder_apple-build__test`, `skip_unit_tests: true`, `only_testing: ["UITestTarget/SuiteForComponent"]`. If no UI tests exist for your component → skip to 5.2. If broken: call `mcp__plugin_solid-coder_apple-build__get_test_failures` for activity logs. Fix and re-run until green.
- [ ] 5.2 **UI tests (full suite)** — call `mcp__plugin_solid-coder_apple-build__test`, `skip_unit_tests: true`, full target. If no UI test suite exists → skip to 5.3. Fix and re-run until green.
- [ ] 5.3 If any step was skipped, explicitly state which step and why.
- [ ] 5.4 Run `git status` and confirm none of this run's files are left uncommitted. Commit any leftovers as in 3.1.6.

## Phase 6: Output

- [ ] 6.1 List every file created or modified
- [ ] 6.2 List the commits created (short SHA + subject)
- [ ] 6.3 Brief summary of what was done and key design decisions made

## Constraints

**Design patterns** — whenever you identify, apply, or reference a design pattern (facade, adapter, decorator, strategy, factory, builder, etc.) call `mcp__plugin_solid-coder_docs__load_pattern` with the pattern name before writing code that uses it. Apply the returned contract.

**Search before creating** — before creating any new type, protocol, or abstraction, call `mcp__plugin_solid-coder_pipeline__search_codebase` with `sources_dir` set to the project root and `tags` containing the type name + keywords from its responsibility. If a match is returned, read the file and reuse or adapt it. Only create if no relevant match exists.

**Extraction** — when splitting a type along responsibility boundaries: each responsibility becomes its own type with protocol-typed dependencies injected via init; no sealed variation points; the original type becomes a facade/coordinator.

**File organization** — protocol + one implementation → same file named after the implementation; additional conformers → separate files named after the conformer; small helpers (<10 lines, or private/fileprivate) → stay inline; new files go in the same directory as the source file; group files sharing a domain prefix into a subdirectory.

**Protocol design** — every conformer must meaningfully implement every method (if a conformer would leave methods empty or crash, the protocol is too wide — split it); client code must not type-check against conformers (`is`, `as?`, `as!`) — if it does the abstraction is wrong.

- Follow the spec — do not invent scope beyond what was asked
- The loaded `rule.md` and `instructions.md`  files are the source of truth for what constitutes a violation and how to write and fix code. MUST be followed. Do not invent additional rules
- Always call `mcp__plugin_solid-coder_pipeline__search_codebase` before creating new protocols, wrappers, or abstractions — see Plan extension above
- Do not produce intermediate plans, JSON artifacts, or structured outputs — write code directly
- Preserve existing public API unless the spec explicitly asks to change it
- Do NOT add code comments, inline comments, or mark comments (// MARK:, // TODO:, // FIXME:) — write self-documenting code instead
- Fix all compiler errors, compiler warnings, and linter errors/warnings — including pre-existing ones unrelated to your changes. "Pre-existing" is not a valid reason to leave a warning or error unfixed.
- NEVER run build or test commands as background tasks — always run in foreground and wait for completion before proceeding.
- NEVER run Phase 5 steps in parallel — always sequential, one step at a time.
- NEVER skip git hooks (`--no-verify`, `-n`, `LEFTHOOK=0`, changing `core.hooksPath`).
- NEVER push.
- NEVER stage files that are not part of the current item.
- NEVER truncate output — no `head`, `tail`, `| head -N`, or line limits on any command, script, or file read. Always read the full content.
- NEVER use `cat`, `head`, `tail`, `less`, or any shell command to inspect source files — use the Read tool. Reading a file you just wrote via `cat` duplicates it in context through a separate channel and wastes tokens.
