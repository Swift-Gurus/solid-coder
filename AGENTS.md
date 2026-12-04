# Repository instructions

## Implementation workflow

1. Plan the requested change and its acceptance criteria. Inspect relevant files and callers. Describe each proposed responsibility with verbs and search for each verb and two domain synonyms before writing. Reuse or extend matching code. Extract and compose shared behavior where responsibilities overlap. Use generics when they preserve a common contract.
2. Delegate coding to GPT-6.2 Sol in Codex or Sonnet 5.5 in Claude Code at medium reasoning effort. Give the subagent the plan, scope, coding rules, and acceptance criteria. For complex work, delegate one deliverable at a time in dependency order. The primary session independently reviews and tests each deliverable before delegating the next, then validates the combined change.
3. Use TDD. See the test fail for the intended reason, implement the behavior, then refactor against the design rules. Fix violations you encounter within scope and clarify uncertain cases. Run focused tests after each small change.
4. Run `mise tasks` from the repository root and use configured `mise run` tasks for project checks. Finish with `mise run lint:check` and `mise run test`, and resolve failures. The root test task must run every module's suite and fail if any required suite fails. Update it when shared defaults miss a suite or required build step. Shared Lefthook checks and fixes staged files at pre-commit, validates commit messages at commit-msg, and runs the root test task at pre-push. For setup, hooks, and skill evaluation, consult `~/.config/mise/README.md`.
5. Preserve unrelated staged and unstaged work. Save deliverables in their final locations, then remove task-created temporary files, directories, and worktrees.

## Design rules

- Give each type one reason to change, one stakeholder, and cohesive state and behavior.
- Inject replaceable dependencies through narrow contracts. Construct them in factories, builders, or the composition root. Keep consumers free of internal construction, default dependency construction, and singleton lookups. Extend behavior with decorators.
- Preserve contract preconditions, guarantees, and invariants across conformers and subclasses. Dispatch through the abstraction.
- Give each interface one cohesive group of at most three requirements for one stakeholder. Separate reading from writing. Use named protocols for dependency contracts.
- Put one primary type in each file. Keep its initial interface, errors, and private helpers with that type when they serve it alone. Use instance methods for behavior and minimize static and free functions.

## Read before changing matching code or creating new code.

Apply the repository rules above when a reference gives a more general default.

- Types and dependencies — [SRP](references/principles/SRP/code/instructions.md), [ISP](references/principles/ISP/code/instructions.md), [OCP](references/principles/OCP/code/instructions.md), and [LSP](references/principles/LSP/code/instructions.md).
- New or duplicated behavior — [DRY](references/principles/DRY/code/instructions.md). Type and file structure — [code smells](references/principles/code-smells/code/instructions.md) and [solid-frontmatter](references/principles/frontmatter/code/instructions.md).
- SwiftUI views — [SwiftUI](references/coding/apple/SwiftUI/code/instructions.md). Swift async code and task lifetimes — [structured concurrency](references/coding/apple/StructuredConcurrency/code/instructions.md).
- Swift unit tests — [unit testing](references/testing/unit/swift/code/instructions.md). Apple UI tests — [UI testing](references/validators/apple/ui-testing/code/instructions.md).
- Python or shell scripts — [script and CLI testing conventions](.claude/rules/scripts-and-tests/scripts-and-tests.md).

## Repository layout

- Group by responsibility within existing packages. Keep interfaces, implementations, and supporting models with their domain. Use filename prefixes to find candidates, then confirm their responsibilities. Add nesting for distinct responsibilities with existing files. Reserve root files for repository-wide concerns or entry points.
- Before changing `tests/`, `testSupport/`, or the shared live-test harness, read [tests/AGENTS.md](tests/AGENTS.md). Mirror production under `tests/` and dedicated support under `testSupport/`. Organize integration tests and support by boundary or interaction. Reserve `testSupport/shared/<purpose>/` for assets with consumers across test areas. Group multi-file fixtures by case and use neutral `fixture-n` names for classification.
- Keep tests isolated, with one suite per file and instance methods that show the flow. Search for existing test support before extracting repeated setup or actions into reusable helpers or fixtures. Keep harness assertions separate from source under review. Load fixtures from their owning or shared support directory and scope searches to the selected fixture or isolated project.
- Distribute `workflows/` as product content. Keep runtime code and workflows independent of development fixtures, harnesses, run artifacts, experiments, and developer-specific paths. Keep `testSupport/` outside the package and apply ordinary review rules. Keep review exclusions independent of fixture placement and test outcomes. Verify distribution configuration and packaged contents before claiming exclusions. Put generated artifacts in configured ignored locations and development handovers in `.claude/docs/`.
- Move one responsibility at a time after inventorying its consumers. Update imports, workflow includes, resource paths, tests, server entry points, manifests, scripts, and packaging references. Preserve public names, workflow IDs, schemas, and behavior unless the task changes them. Keep one canonical location and add compatibility shims only for demonstrated consumers. Separate structural and behavior changes unless both are requested. Check imports, workflow loading, and tests after each move. Verify distribution dependencies when moving public assets or runtime code.
