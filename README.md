# solid-coder

SOLID Coder drives AI-assisted work through **client-defined workflows with
required steps, evidence, and validation**. The flow engine controls which steps
can run and which submitted results are accepted before the workflow advances.

Clients can define their own workflows and checks. The bundled workflows apply
the same engine to principle-based source review. Claude Code and Codex plugin
integrations supply MCP tools and hooks for enforcing the workflow around agent
actions.

## How the workflow engine works

A client maps a request, such as "research this", to a workflow and starts a run.
The workflow defines the required work: deterministic tool operations, model
reasoning, evidence to collect, output schemas, validation conditions, and any
independent reviewer sessions. The engine returns the ready work and accepts
completion only through the workflow's submission and validation contract.

```mermaid
flowchart TD
    Request[User request] --> Client[AI client and model]
    Definition[Client-defined workflow and validations] --> Engine[Flow engine and recorded run state]
    Client -->|Start run or submit evidence| Engine
    Engine --> Step{Ready step}
    Step -->|Deterministic work| Tools[Tools, scripts, and registered MCP operations]
    Step -->|Reasoning| Agent[Agent produces an evidence-backed result]
    Step -->|Independent review| Reviewer[Separate session or agent validates the result]
    Tools --> Validate[Validate outputs, evidence requirements, and conditions]
    Agent --> Validate
    Reviewer --> Validate
    Validate -->|Accept| Next{Required work remains?}
    Validate -->|Reject| Retry[Return rejection reasons and retry within limits]
    Retry --> Engine
    Next -->|Yes| Engine
    Next -->|No| Complete[Workflow completed]
    Client -->|Attempt to stop or perform a protected action| Hook[Host lifecycle hook]
    Hook -->|Check active run| Engine
    Engine -->|Required work pending| Block[Block and return the pending work]
    Engine -->|Completed or failed| Finish[Allow completion and report the outcome]
```

The engine runs deterministic steps itself and holds dependent work until its
prerequisites are accepted. A model cannot complete a required step merely by
saying it did the work: it must submit the required result, and failed validation
keeps that step pending or rejected. Attempts and turn limits make stalled runs
fail explicitly rather than remain locked forever.

The execution contract is model-independent. A compatible AI client can drive
model-owned steps through MCP; its host integration supplies lifecycle hooks and
the adapters needed for delegated sessions. The shipped integrations support
Claude Code and Codex, with a local-model review backend as well. Stop/action
blocking depends on those host integrations being present and enabled.

### Example: evidence-backed research

A client-defined research workflow could require:

1. Search the web and submit sources with evidence for each claim.
2. Query the client's database and submit the relevant records or query results.
3. Produce a draft tied to both sets of evidence.
4. Require an independent validation step before the run can finish. If the agent
   tries to stop with validation still pending, the host hook blocks completion
   and directs it to the remaining step.
5. Pass the draft and evidence to a separate reviewer session or agent to check
   for unsupported claims, contradictions, and missing evidence.
6. Accept the result, or reject it with reasons and require correction before
   successful completion.

This is an example of a client-authored workflow, not a bundled web/database
integration. Clients define what counts as evidence and how to validate it.
Schema and execution checks are deterministic; judging whether a claim is
supported can be assigned to a reviewer. The current main-session Stop hook
checks active-run progress; it does not automatically create this research
workflow or launch a fact-checker for every answer. Enforcement of a delegated
subagent's own unfinished isolated run remains separate, deferred work.

### Example: gate on write

With workflow review selected, a source-write hook starts the bundled
`solid-gate-on-write` workflow against the exact proposed source buffer. The
review gathers source evidence, applies the configured rules, and produces an
outcome before the file is written.

```mermaid
flowchart LR
    Write[Proposed source write] --> Hook[Pre-write hook]
    Hook --> Review[Bundled review workflow]
    Review --> Decision{Review outcome}
    Decision -->|Accepted| Apply[Allow the write]
    Decision -->|Blocking findings| Block[Block with findings and correction guidance]
    Block --> Revise[Agent revises the proposed change]
    Revise --> Write
    Decision -->|Review incomplete or failed| Failure[Block and report the review failure]
```

The legacy healthcheck remains an alternative review path. Select the path with
`[feature_flags].health_check_mode`; both use the source-write hook, while their
native review rules remain distinct.

## Current capabilities

- Source-write review through the legacy healthcheck or the flow engine.
- Executable workflows and bundled principle-review workflows.
- Plugin skills for authoring and validating specs, implementing changes, reviewing code, and refactoring.
- Apple build, test, and lint tools, with build logs and test-failure inspection.

The `build-spec`, `implement`, and `code` skills cover spec-driven coding. The
`code-review` skill starts the aggregate review workflow through `flow-engine`.
The plugin includes supporting Claude Code agents in `agents/`. The
`version-bumper` skill is available when working in the repository checkout.

Both plugin manifests register five MCP servers.

- `docs` supplies principle rules, patterns, and fix guidance.
- `pipeline` supplies codebase search, review result collection, and finding submission.
- `flow-engine` runs executable workflows.
- `specs` parses and queries specs and loads their ancestor context.
- `apple-build` runs Apple builds, tests, and linters.

## Requirements

| Requirement | When needed |
| --- | --- |
| `uv` or `python3.12` on the host's `PATH` | Creating the plugin's own runtime on first use |
| The selected Claude or Codex CLI, configured and authenticated | Reviews using that backend |
| A running local inference server | Reviews using `backend = "local"` |
| Xcode and its Swift/SourceKit toolchain on macOS | Apple builds/tests and Swift semantic analysis |
| mise, Ruff, pytest, and the existing Ruby/Lefthook setup | Development and repository checks |

## Setup

Install or update solid-coder through your host's plugin manager. Both Claude
and Codex plugin manifests are included in this repository.

For development from a checkout:

```bash
mise install
mise run install
```

This creates the project `.venv` and installs development dependencies. Ruby is
inherited from the machine's global setup; the existing Lefthook and
conventional-commit setup is preserved.

The plugin needs no manual Python provisioning. On first use its launcher
creates a private runtime from `requirements-runtime.txt` at
`~/.local/share/solid-coder/runtime/venvs/<hash>` (override the location with
`SOLID_CODER_RUNTIME_HOME`) and runs every MCP server and hook inside it. A
repository's or checkout's Python selection therefore does not matter, and a
changed `requirements-runtime.txt` gets a fresh runtime automatically.

## Configuration

Commit project settings in `.solid-coder/config.toml`. Put personal project
overrides in `.solid-coder/config.local.toml` and keep that file out of Git.
Mise reads `.config/mise/config.toml` for development tools and tasks. Codex
reads its own `config.toml` for client settings. The tables below configure the
solid-coder plugin.

### File locations and precedence

The loader starts from the operation's explicit project or working directory
when supplied, then checks `CLAUDE_PROJECT_DIR`, then uses the process working
directory. It resolves that directory to an absolute path before looking for
configuration.

| Precedence, lowest first | File locations |
| --- | --- |
| User defaults | `~/.config/solid-coder/config.toml`, falling back to `~/.solid-coder/config.toml` |
| Project settings at each directory | `.solid-coder/config.toml`, falling back to `.config/solid.coder/config.toml` |
| Personal overrides at that directory | `.solid-coder/config.local.toml` |

Within Git, the nearest ancestor with a `.git` file or directory is the project
boundary. The loader walks from that root down to the effective directory,
applying the project file and then the local file at each level. A deeper project
file can therefore override an ancestor's local file. Outside Git, the standard
loader checks only the effective directory for project and local files. Spec
naming has a separate lookup described under [spec filenames](#spec-filenames).

Each alias pair uses the first existing path. If a selected file is unreadable,
contains malformed TOML, or fails schema validation, the loader reports its
path and the reason. Fix the selected file to continue. An alias is tried only
when its preferred path is absent.

Tables merge recursively by key. A later scalar or array replaces the earlier
value at that key. Explicit `false`, `0`, and `[]` are values and override earlier
settings for fields that allow them. After merging, the typed loader fills
omitted settings with the defaults listed below.

### Example project configuration

This `.solid-coder/config.toml` enables legacy source review with Codex and
excludes fixture files from the write gate.

```toml
code_review_on_write_enabled = true

[llm]
backend = "codex"
timeout = 1000

[feature_flags]
health_check_mode = "legacy"

[hooks.pre_write_gate]
exclude = ["tests/fixtures/**"]
```

With this `.solid-coder/config.local.toml`, the merged settings use the
`codex` backend, a 900-second timeout, `legacy` review mode, and an empty
exclusion list.

```toml
[llm]
timeout = 900

[hooks.pre_write_gate]
exclude = []
```

Omitting `model` uses the CLI's default if no other layer sets it. Select
`health_check_mode = "workflow"` for flow-engine source review. Place the root
review flag before any TOML table header so it applies at the top level.

### Root settings

| Key | Type | Default | Meaning |
| --- | --- | --- | --- |
| `code_review_on_write_enabled` | Boolean | `false` | Enables source review by the pre-write gate. Independent hook protections have their own controls. |

### `[llm]` — review backend

| Key | Type | Default | Meaning |
| --- | --- | --- | --- |
| `backend` | String | `"claude"` | Selects the review runner. The runner recognizes `"claude"`, `"codex"`, and `"local"` case-insensitively and falls back to Claude for unrecognized strings. |
| `model` | String | `"local"` | Model identifier for the selected backend. For Claude/Codex, `""`, `"claude"`, `"codex"`, and `"local"` use the CLI's default model. For the local backend, the value is sent to the local server. |
| `timeout` | Integer, seconds | `300` | Timeout used for review subprocesses and associated gateway calls. The host hook's separately configured timeout can still limit a run. |
| `tool_output_token_limit` | Positive integer, tokens | `500000` | Tool-response budget for Claude and Codex review sessions. Claude receives `MAX_MCP_OUTPUT_TOKENS`. Codex gate sessions receive the global budget and matching per-tool limits. Client ceilings and per-tool character limits still apply. |
| `host` | String, URL | `"http://localhost:8080"` | Local inference server address when `backend = "local"`. |
| `debug` | Boolean | `false` | Enables extra legacy-review diagnostic output. |
| `codex_home` | String | `""` | Accepted for compatibility. Current production runners ignore it. |
| `bare_session_model` | String | `""` | Accepted for compatibility. Current production runners use `model`. |

Use the selected CLI's normal installation and authentication. The Codex
runner rejects model names beginning with `claude-`.

### `[hooks.<name>]` — per-hook exclusions

| Key | Type | Default | Meaning |
| --- | --- | --- | --- |
| `exclude` | Array of glob patterns | `[]` | Paths excluded from the named hook. For the source-write gate, use `[hooks.pre_write_gate]`. |

`"tests/**"` matches files beneath a `tests` directory because `**` spans
directory segments. The source-write gate reads `hooks.pre_write_gate.exclude`.
To extend an inherited list, include its existing patterns in the replacement
array.

### `[flow_engine]` — execution permissions and concurrency

| Key | Type | Default | Meaning |
| --- | --- | --- | --- |
| `permitted_executables` | Array of strings | `[]` | Executors allowed for workflow command/script steps, such as `["python3", "bash", "sh"]`. An empty list rejects command/script executors when loading workflows. |
| `max_parallel_sessions` | Integer, at least `1` | `4` | Limits concurrent session-delegate work for the project. Native subagents use the host's capacity. |
| `parallel_delegate` | `"session"` or `"subagent"` | `"session"` | Default worker for workflow includes in parallel groups. `session` launches a linked session automatically. `subagent` offers a native worker to a capable host. An explicit `delegate` on the include takes precedence, followed by an inherited group setting. |

See the [workflow YAML reference](.claude/docs/workflow-yaml-reference.md#flow-engine-configuration)
for the workflow execution contract.

### `[feature_flags]` — review and workflow modes

| Key | Type | Default | Meaning |
| --- | --- | --- | --- |
| `health_check_mode` | `"workflow"` or `"legacy"` | `"workflow"` | Selects flow-engine or legacy source-health review. |
| `flow_plain_text_response` | Boolean | `true` | Presents flow responses as compact text. Set `false` for structured JSON responses. |
| `flow_submission_format` | `"nested"` or `"flat_array"` | `"nested"` | Selects the model-facing output-submission envelope recorded for a workflow run. |

See [experimental flat submissions](.claude/docs/workflow-yaml-reference.md#experimental-flat-submissions)
for examples. Presentation format and submission format are separate settings.

### `[frontmatter]` — project metadata vocabulary

| Key | Type | Default | Meaning |
| --- | --- | --- | --- |
| `additional_categories` | Array of strings | `[]` | Adds project-specific `solid-category` names to the bundled vocabulary. |

Names must contain lowercase ASCII letters, with optional single hyphens between
words, such as `"domain-policy"`. Empty names and placeholders such as `"misc"`,
`"other"`, `"stuff"`, and `"todo"` are rejected. Adding categories does not disable
frontmatter review.

### `[inference]` — local model requests

The local backend sends these settings with its `/v1/chat/completions` requests.

| Key | Type | Default | Meaning |
| --- | --- | --- | --- |
| `temperature` | Number | `0` | Sampling temperature; lower values reduce randomness. |
| `top_k` | Integer | `20` | Limits sampling to the highest-ranked candidate tokens. |
| `top_p` | Number | `0.95` | Probability-mass cutoff for nucleus sampling. |
| `min_p` | Number | `0.05` | Filters tokens by probability relative to the most likely token. |
| `repeat_penalty` | Number | `1.1` | Penalty applied to repetition. |
| `max_tokens` | Integer | `4096` | Maximum generated tokens requested from the local server. The server interprets special values such as `-1`. |

### `[server]` — legacy local llama-server launcher

The checkout's [`scripts/run-local-llm.sh`](scripts/run-local-llm.sh) starts
`llama-server` using `[server]` from the standard layered TOML files above. Its
legacy `.claude/solid-coder-local.toml` banner names an obsolete path. The launcher
uses `python3` on `PATH` to invoke [`scripts/config_get.py`](scripts/config_get.py),
so it needs a Python with the repository dependencies installed. This helper
reads raw merged values and prints its command-line fallback for a missing key.
The launcher's fallbacks can therefore differ from the typed model defaults.

| Key | Type | Python default | Launcher fallback | Meaning |
| --- | --- | --- | --- | --- |
| `model` | String | `""` | `"Qwen3.6-35B-A3B-UD-Q4_K_XL.gguf"` | GGUF filename searched for beneath `~/.cache/huggingface`. |
| `port` | Integer | `8080` | `8080` | HTTP server port; align it with `[llm].host`. |
| `ctx_size` | Integer, tokens | `65536` | `32768` | Server context size. |
| `gpu_layers` | Integer | `99` | `99` | Layers requested for GPU offloading. |
| `parallel` | Integer | `1` | `1` | Parallel server request slots. |
| `batch_size` | Integer | `2048` | `2048` | Logical prompt-processing batch size. |
| `ubatch_size` | Integer | `512` | `512` | Physical prompt-processing micro-batch size. |
| `mlock` | Boolean | `true` | `false` | Setting for locked model memory. See the launcher limitation below. |
| `seed` | Integer | `42` | `-1` | RNG seed passed to the local server. |
| `reasoning` | String | `"auto"` | `"off"` | Value forwarded to `llama-server --reasoning`, such as `"on"`, `"off"`, or `"auto"`. |

The current launcher checks for the lowercase string `true` before adding
`--mlock`. `config_get.py` prints the TOML boolean `true` as `True`, so that
setting currently leaves `--mlock` off.

### Spec filenames

Omit the `[specs]` table across all configuration layers to keep `Spec.md` and
the legacy `SPEC-001` numbering. An empty `[specs]` table opts into numbered
filenames using the defaults below for keys that no layer sets.

| Key | Type | Default within `[specs]` | Meaning |
| --- | --- | --- | --- |
| `root` | Optional path string | Unset | Selects the default spec tree. Use `""` to clear an inherited root and restore discovery. |
| `prefix` | String of letters, digits, underscores, or hyphens, or empty | `"SPEC"` | Prepended with a hyphen to the number. Use `""` for numbers like `002`. |
| `extension` | String beginning with a dot, followed by one or more letters, digits, underscores, dots, or hyphens | `".spec"` | Suffix for numbered files. |
| `number_width` | Positive integer | `3` | Minimum number of digits for new spec numbers. Examples include `SPEC-002` and `002`. |

Spec naming starts at the selected spec tree. Within Git, it reads project
layers from the nearest Git root through the selected directory. Outside Git,
it walks up to the first directory with project config files. If those project
layers have no `[specs]` table, the same lookup falls back to the caller's
working directory. The selected project's naming keys override user defaults.
An explicit empty table selects that project while preserving any inherited
keys and filling the rest with model defaults.

Root selection follows this order.

1. An explicit `--specs-root` or MCP `specs_root` wins. Relative overrides resolve
   from the command or MCP server's working directory. The build/find query
   scripts, Gateway spec commands, and `/solid-coder:validate-spec` also accept
   `--root-folder`. Use the `specs_root` field for MCP requests and pass absolute
   paths between tools.
2. Otherwise, use `[specs].root` from the effective config at the invocation
   directory. An absolute path is used directly. A relative path resolves from
   the nearest Git root, or from the invocation directory outside Git. Write an
   absolute path for a home-directory root because TOML values do not expand `~`.
3. Otherwise, a tool given a spec file can infer a containing `.claude/specs`
   or `.agents/specs` tree. General discovery first checks the nearest Git root
   for `.claude/specs`, then for `.agents/specs` if numbered naming is configured.
   If neither qualifies, it searches from the invocation directory up to the
   Git boundary for `.claude/specs`, then for eligible `.agents/specs` trees.
   Outside Git, it searches the invocation directory and its parents in that
   same order. If no tree is found, new specs use `.claude/specs` at the Git root
   or, outside Git, at the invocation directory.

This minimal example selects `.agents/specs` and uses the default numbered
filenames. Put it in `.solid-coder/config.toml` or use
`.solid-coder/config.local.toml` for a personal project override. The same
setting can be a user default.

```toml
[specs]
root = ".agents/specs"
```

With `CLAUDE_PLUGIN_ROOT` set to the plugin directory, run these commands from
your project:

```bash
mkdir -p .agents/specs
sh "$CLAUDE_PLUGIN_ROOT/mcp-server/runtime/run-python.sh" skills/find-spec/scripts/find-spec-query.py scan
sh "$CLAUDE_PLUGIN_ROOT/mcp-server/runtime/run-python.sh" skills/find-spec/scripts/find-spec-query.py next-number --specs-root .agents/specs
sh "$CLAUDE_PLUGIN_ROOT/mcp-server/runtime/run-python.sh" skills/build-spec/scripts/build-spec-query.py resolve-path epic SPEC-001 example --specs-root .agents/specs
```

For an empty tree, `resolve-path` previews `.agents/specs/SPEC-001-example/SPEC-001.spec`.
Use the number returned by `next-number` when the tree already contains specs.
To create a spec interactively, run `/solid-coder:build-spec --specs-root .agents/specs`.
For a spec in that tree, run `/solid-coder:validate-spec --root-folder .agents/specs <spec-file-path>`.
With `prefix = ""`, the corresponding first spec is `001-example/001.spec`
with `number: 001` in its YAML frontmatter. A numbered filename and its frontmatter
number must match. Discovery includes existing `Spec.md` files in a mixed tree
and counts both forms when calculating the next number. See the [spec folder
reference](spec-driven-development/specs/README.md#folder-structure).

### Applying changes and diagnosing configuration

- Subsequent review operations read the updated settings. Restart `llama-server`
  to apply `[server]` changes. Existing workflow runs retain their recorded
  submission format.
- Repository/local settings can override a value you expect to inherit. Check
  both files and any nested configs before changing a default.
- The loader validates each selected file before using its values. Unknown
  keys and tables are errors, even when an operation reads only one section.
  For example, `[slack]` is outside the accepted schema.
- `SOLID_CODER_TEST_MODEL_PROFILE` selects a replacement `[llm]` section for the
  test harness. Use the user TOML file for normal shared defaults.

The [configuration schema](mcp-server/health/config/solid_coder_config.py)
defines the supported keys. The committed [project configuration](.solid-coder/config.toml)
shows the settings chosen for this repository.

## Documentation

- [Configuration reference](#configuration)
- [Workflow YAML reference](.claude/docs/workflow-yaml-reference.md)
- [Testing guide](tests/README.md)

## Development and release checks

```bash
mise run lint:check
mise run test
mise run release:check
```

`lint:check` runs Ruff's lint and format checks without modifying files. `test` runs non-live groups in separate
processes. Live model checks require their own profiles, authentication, and
MCP setup and run separately after non-live checks pass.

`release:check` runs lint, non-live tests, and the installed-plugin smoke check
in that order, completing fixes before tests start.
The smoke check copies the distribution outside the checkout, uses an empty
home and base Python, and verifies MCP initialization, hook startup, and
schema-invalid-config denial. It does not invoke a model or prove a live
reviewer completed a source-write review.

The version-bumper runs that smoke guard before changing either plugin version.
The GitHub release-check workflow runs it with explicitly provisioned runtime
dependencies. Required remote status checks still depend on repository branch
protection.
