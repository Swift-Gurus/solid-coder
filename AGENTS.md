# Repository organization

These are standing rules for adding and maintaining repository content. Task plans, migration status, and temporary decisions belong in handovers, not in this file.

## Group files by responsibility

- Group related files into named folders. Do not accumulate unrelated implementation files at the root of `mcp-server` or inside another broad package.
- Use common filename prefixes as a starting point for finding groups, then confirm that the files serve the same responsibility. Examples include `subprocess_*`, `stdio_*`, and `tool_*`.
- Within a group, use nested folders for distinct responsibilities when the contents justify them. For example:

  ```text
  mcp-server/
    subprocess/
    stdio/
      incoming/
      outgoing/
    tool/
      registration/
      formatting/
      store/
  ```

- The example illustrates grouping, not a mandatory complete tree. Inspect existing packages before choosing a destination; extend an appropriate package instead of creating a competing one.
- Keep domain-specific implementations with their domain. A scoring formatter belongs with scoring; a session store belongs with sessions. A shared suffix such as `store` or `formatter` alone does not justify combining unrelated files.
- Keep interfaces, implementations, and supporting models close to the responsibility they serve. Avoid generic dumping grounds such as `misc`, `helpers`, or `utils` for code with an identifiable owner.
- Add nesting when it makes responsibilities clearer. Do not create empty folders or chains of single-file folders for hypothetical future code.
- Root-level files should have a clear repository-wide or entry-point purpose. Inspect related files before adding another root-level module.

## Organize tests around production code

- Before changing `tests/`, `testSupport/`, or the shared live-test harness, read [tests/AGENTS.md](tests/AGENTS.md) for the testing conventions. This explicit reference also applies when working from the repository root or in `testSupport/`.
- Tests belong under `tests/`. Mirror the production directory structure so the tests for a component are easy to find: `mcp-server/subprocess/` maps to `tests/mcp-server/subprocess/`, and `mcp-server/stdio/incoming/` maps to `tests/mcp-server/stdio/incoming/`.
- Keep fixtures, mocks, fakes, and other test support under root-level `testSupport/`, separate from test bodies and public production packages.
- Dedicated support mirrors the owning production/test responsibility beneath `testSupport/`, including nested groups. For example, flow-engine rule fixtures belong under `testSupport/flow-engine/rules/<rule>/fixtures/`; support for a dedicated integration run belongs under `testSupport/integration-tests/<boundary>/<run>/`. Do not flatten unrelated cases into one folder.
- Put assets under `testSupport/shared/<purpose>/` only when they are actually shared across test areas. For example, search fixtures used by skill, gateway, and pipeline tests belong under `testSupport/shared/search-codebase/`. Inspect consumers before deciding ownership.
- Integration tests can have a dedicated area such as `tests/integration-tests/mcp/`, organized by the boundary or interaction being tested. Their support follows the same structure under `testSupport/`.
- For example:

  ```text
  tests/
    mcp-server/
      subprocess/
        test_subprocess_runner.py
      stdio/
        incoming/
        outgoing/
    workflows/
      review/
        rules/
          unit-testing/
            test_unit_testing_validation_flow.py
    integration-tests/
      mcp/
        test_request.py
  testSupport/
    mcp-server/
      subprocess/
        mocks/
    flow-engine/
      rules/
        unit-testing/
          fixtures/
    shared/
      search-codebase/
  ```

- Create only the folders that contain needed files. Keep each multi-file fixture in its own directory so its source and support files form one case.
- For model-classification fixtures, use neutral `fixture-n` names and avoid names that reveal the expected classification.

## Separate public assets from development assets

- `workflows/` contains public workflow definitions and resources required by those workflows. Treat it as distributed product content.
- Public workflows and runtime code must not depend on test fixtures, harness code, local run artifacts, temporary experiments, or developer-specific absolute paths.
- Test harnesses contain execution and assertion code and load fixtures from their owning or shared `testSupport/` directory. Keep assertions separate from the source under review. Scope source searches to the selected fixture directory or isolated test project, rather than the entire repository.
- `testSupport/` is development content and must remain outside the public package. Its placement does not itself establish review exclusions; do not add exclusion overrides merely to make tests pass.
- Put generated run/build artifacts in the configured ignored artifact directories. Keep temporary experiments out of public workflows and production packages; remove them when no longer needed.
- Keep development handovers in `.claude/docs/`, following the existing convention.
- Check actual distribution configuration and packaged contents before claiming that development files are excluded. Git ignore rules and hook exclusions do not establish packaging boundaries.

## Maintain structure as code changes

- Reorganize one coherent responsibility at a time. Inventory related files and consumers before moving them.
- Update imports, workflow includes, resource paths, tests, server entry points, plugin manifests, scripts, and packaging references affected by each move.
- Preserve public tool names, workflow IDs, schemas, and behavior unless their change is explicitly part of the task.
- Prefer one canonical location over duplicate copies. Introduce compatibility shims only for a demonstrated consumer that still needs the old path.
- Run the relevant import, workflow-loading, and test checks after each coherent move. Verify distribution dependencies when moving public assets or runtime code.
- Keep unrelated staged and unstaged work intact. Keep structural moves separate from behavior changes unless both are explicitly part of the task.
