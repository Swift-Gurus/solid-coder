# Principle Test Harness

Convention-based test infrastructure for principle integration tests.

## Directory structure

```
tests/
  harness/           Offline harness tests, mirroring testSupport/harness/
  mcp-server/        Runtime tests, mirroring production packages
  workflows/review/  Workflow assertions and deterministic rule tests
  integration-tests/ Shared live entry point and tests grouped by boundary
  scripts/           Repository script tests
  skills/            Skill script tests, mirroring skill paths
  run_principle_tests.py   CLI entry point
testSupport/
  harness/           Reusable runners, parsers, assertions and fixture support
  harness/models/    Named model profile TOML files
  flow-engine/rules/ Rule-owned fixture and expectation trees
    srp/
      fixtures/      fixture-N.<ext> source files to review
      expectations/  fixture-N.json expected results and evidence checks
  integration-tests/ Boundary-owned fixture projects and private benchmark workflows
  mcp-server/        Runtime mocks and fixtures, mirroring production responsibilities
  shared/            Assets consumed by multiple test areas
```

Rule assets have one canonical location under `testSupport/flow-engine/rules/<rule>/`. The legacy CLI resolves reference-rule paths to those same directories. Public `workflows/` contains only distributed workflows; private benchmark YAML lives under `testSupport/integration-tests/mcp/review-benchmarks/workflows/` and is staged into isolated test projects.

## Fixture and expectation convention

Each fixture file `fixtures/fixture-N.<ext>` pairs by stem with `expectations/fixture-N.json`. Multi-file cases keep source and support together in a fixture directory. These files describe expected results; they do not select the model or describe test invocation scenarios. Legacy expectations use `findings`:

```json
{
  "findings": [
    {
      "unit_name": "UserManager",
      "metric_id": "SRP-2",
      "severity": "SEVERE",
      "metrics": { "cohesion_groups": 2 }
    }
  ]
}
```

- `metrics` is optional and skipped from comparison when absent.
- An empty `findings` list marks the fixture compliant — the test passes only if the flow reports no findings.
- The same owning file can contain `live.<workflow-id>` with typed metric expectations and reusable checks for classification records, reasoning/evidence, provenance, ordering and grounding. Several workflows can have expected results for the same source.
- Workflow, fixture and model selection come from runner arguments. There are no per-rule live suites or rule invocation manifests.

## Model profiles

Model profiles live in `testSupport/harness/models/<name>.toml`. Example:

```toml
[llm]
backend = "claude"
model = "claude-opus-4-5"
```

Live pytest execution requires an explicit `--model <name>`. Backend implementations remain shared; adding a model profile does not require a new suite. The older standalone CLI retains its project-config fallback.

```bash
pytest --live --model codex
pytest --live --model codex --workflow srp --execution aggregate --fixture fixture-1
pytest --live --model codex --mode legacy
pytest --live --model codex --workflow lsp,srp --fixture /path/to/fixture-1.swift --expectation /path/to/expected.json
pytest --live --model codex --protocol
pytest --benchmarks --model codex
```

Without `--live` or `--benchmarks`, pytest runs offline tests only. The four default live cases cover compliant and violating sources through the real legacy and aggregate flow-engine write gates. `SolidGateOnWriteE2ELiveBase` is the shared live review class; runner arguments choose its gate or selected-workflow invocation.

Workflow debugging requires an explicit fixture, uses aggregate execution and loads its canonical expectations. Pass `--expectation` for a custom file; repeat it once per workflow or provide one file with all selected workflow mappings. There is no automatic rule fixture sweep or granular live matrix. Distinct protocol boundaries and benchmarks remain opt-in.

Every live case reports token usage, model turns, elapsed time and artifact locations on success or failure. Unavailable capture is reported explicitly. Collection-only selection checks do not start models.

## Running unit tests

```bash
python3 -m pytest tests/harness -q
```

Run the hooks test suite (includes `hc_config` seam tests):

```bash
python3 -m pytest tests/mcp-server/hooks -q
```

## Running principle tests (requires live CC+MCP servers)

```bash
python3 tests/run_principle_tests.py \
  --principle references/principles/SRP \
  --flow health \
  --model opus
```

Flags:

| Flag | Default | Description |
|------|---------|-------------|
| `--principle` | required | `references/` path to the principle |
| `--flow` | both | `apply` or `health` |
| `--fixture` | all | restrict to a single fixture stem |
| `--model` | project toml | model profile name |
| `--mode` | `direct` | `direct` (runs flows) or `e2e` (deferred) |
| `--timeout` | model profile's `llm.timeout` | per-fixture timeout in seconds; overrides the model profile |

Exit code 0 when all fixtures pass, 1 when any fail.

## Output

Per-run output is written to `.solid-coder/logs/tests/<day-time>/<model>/<category-path>/`. This directory is gitignored.
