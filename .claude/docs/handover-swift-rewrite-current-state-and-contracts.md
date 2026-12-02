# Swift rewrite handover: current behavior, evidence and contracts

Date: 2026-11-09, America/Toronto.

## 1. Stop point and authority

The user stopped the Python implementation/prompt-redesign work after repeated regressions and scope expansion. They are considering manually implementing a Swift replacement to regain control over design and behavior. This document records the current system; it does not authorize a rewrite, further Python refactoring, a release or another model run.

The request for this checkpoint is documentation only. No production/test/workflow code changes, model calls or new test executions are part of this handover. Findings described as tested below refer to saved earlier evidence, not fresh validation on November 9.

**User clarification: the Swift rewrite starts with the general workflow engine.** The engine controls what work an LLM receives, what results are admissible and when execution can advance. Its driving surface can be MCP, or a CLI that drives LLM sessions using workflows. Source analysis, classifications and deterministic review scoring are a later application of that engine, not its foundational execution flow.

Current branch: `codex/fix/sg-na/git-fixture-isolation`.

Current HEAD: `d5d28fb2a291301f3d979c5b78d3d1a15456387e` (`fix(codex): git fixture isolation`). The checkout has substantial modified and untracked implementation, support and test files. Several completed fixes described below are in the working tree, not in HEAD. Preserve that work. Do not reset, mass-stage, mass-commit or infer implementation status solely from Git history.

Both checkout plugin manifests currently say **1.7.24**. An earlier handover records a separate guard-only **1.7.25** release from main (`0154f407`) and an app update. These are different states. The installed plugin's active source/version was not reverified for this documentation checkpoint.

### Immediate status

- The executable Python engine remains the current implementation.
- The latest saved full aggregate violating-fixture run completed and passed its existing test after a CS schema-guidance change.
- The latest saved aggregate compliant-fixture test still failed because required ISP coverage was missing, although the engine completed and the gate allowed the write.
- Legacy deny/allow and explicit production-child Stop tests passed in the last saved five-case sweep.
- Repeated-instruction compaction is **not implemented**.
- No approved replacement prompt/schema has been established.
- The proposed ideal-prompt live experiment **never started**. Do not resume its diagnostic script automatically.

## 2. What led here

The longer task began with migrating unit-testing review rules into reusable YAML workflows. It expanded into repository organization, a generic live harness, transcript readers, semantic provenance, client output-budget/tool policy, MCP argument validation and child Stop enforcement.

The last successfully exercised workflow change was narrower: move CS guidance into schema descriptions and compare one saved failing aggregate case with one post-change Codex run. That run passed, but remained significantly more expensive than legacy.

Investigation then found large repeated task definitions, repeated schemas and internal addressing data in the aggregate request. The user requested shared workflow instructions and a single assignment matrix. Drafting incorrectly expanded into a new response protocol and fixture-specific schema construction. Subsequent corrections produced a generic `results` draft, but that draft is not accepted by the existing MCP and still lacks fresh analysis/assignment data needed for a valid experiment. Those drafts are design artifacts, not implementation or regression oracles.

The latest user correction before stopping was:

1. Why replace the existing `submissions: [{id, result}]` mechanism?
2. The experiment must provide actual code-analysis output from the started flow, not just source text and manually copied facts.

Those points were not implemented or experimentally validated. They are the exact discussion stop point.

## 3. Engine-first architecture and responsibility boundaries

### 3.1 Rewrite foundation: shared workflow runtime, alternative drivers

```mermaid
flowchart TB
    YAML[Workflow definitions and parameters] --> Engine[Shared workflow engine]
    Caller[Caller LLM session] <--> MCP[MCP driver]
    MCP <--> Engine
    CLI[CLI workflow driver] <--> Engine
    CLI <--> Clients[LLM session adapters]
    Engine <--> State[Run state, events and replay]
    Engine <--> Executors[Registered operations, commands and scripts]
```

The engine loads the workflow, resolves eligible steps, executes engine-owned work, constructs instructions and output contracts for model-owned work, validates submissions, records outcomes and selects the next work. Successful completion, recoverable rejection, attempt exhaustion and terminal failure are engine decisions.

Two driving arrangements share that runtime:

- **MCP-driven:** an existing LLM session calls flow_start/flow_next. The server determines current admissible work and returns its instructions/schema. The caller performs the task and submits its result; the engine validates and advances.
- **CLI-driven:** a CLI runs a selected workflow, asks the same engine for current work, launches or continues LLM sessions through adapters, submits their results to the engine and repeats until a terminal outcome. Session creation/continuation policy belongs to the driver and workflow contract; scheduling and validation must not be reimplemented by the CLI.

The current repository implements the MCP workflow surface, session runners and delegate/session execution. Its existing `mcp-server/cli/` is gateway-tool CLI infrastructure; this handover does not claim that a complete standalone CLI workflow driver already exists. CLI-driven workflow execution is the requested architectural alternative for the rewrite.

Generic model-owned tasks need not analyze source or classify code. They may collect user input, research, generate an artifact or perform another declared task. The engine owns the workflow progression and output contract regardless of domain. Source analysis and review scoring plug in through operations and workflows after this foundation works.

MCP determines accepted work and progression; it does not physically guarantee every behavior of an external LLM. The existing Stop hook and authoritative terminal-state checks supply lifecycle enforcement where integrated.

### 3.2 Current source-review consumer of the engine

```mermaid
flowchart TB
    Parent[Parent coding session] --> Hook[Pre-write hook: exact proposed write]
    Hook --> Choice[Configured health-check mode]
    Choice --> Legacy[Legacy child: documentation + findings + fixes]
    Choice --> Start[Workflow parent: verify introductions and start isolated run]
    Start --> Analyze[Engine-owned source analysis and review preparation]
    Analyze --> Child[Review child: classifications and evidence]
    Child --> MCP[MCP: argument validation and submission dispatch]
    MCP --> Engine[Engine: binding, scheduling, validation and persistence]
    Engine --> Score[Deterministic metrics and rule results]
    Score --> Gate[Parent checks authoritative completion and outcome]
    Legacy --> Gate
    Stop[Bound child Stop hook] --> Engine
    Gate --> Decision[Allow, deny or diagnostic incomplete-review block]
```

For this review consumer, the server owns scheduling, source facts, identities, validation, counting, thresholds, state and persistence. The model owns semantic classifications with source-grounded reasoning and evidence. A model's confident answer, a successful tool call, and a correct classification are different things. These domain-specific tasks do not define the general engine's required first workflow.

The parent gate is authoritative even if a child says it is finished. A blocked incomplete review is enforcement working; it is not successful review completion.

## 4. Implemented feature inventory

The following is an inventory of source-backed capabilities, not a claim that all have recent live validation or should all be rewritten at once.

### 4.1 MCP, transport and registration

Four logical endpoints are packaged for both supported client layouts:

| Endpoint | Advertised production tools | Notes |
| --- | --- | --- |
| flow-engine | `flow_start`, `flow_next` | Canonical workflow endpoint. |
| pipeline | `search_codebase`, `submit_batch_findings`, `submit_fix`, `get_output_path` | Legacy review/search surface. More registrations exist in source but the enabled-tool filter restricts advertisement. |
| docs | `load_pattern`, `get_candidate_tags`, `score_severity`, `load_fix_for_violation`, `load_detection_rules`, `load_rules` | Rule documentation, activation tags and legacy scoring/fix guidance. Old function/header inventories are broader than the advertised set. |
| apple-build | `build`, `test`, `lint`, `get_log`, `get_test_failures`, `detect_build_system` | Tuist, workspaces, Xcode projects and Swift packages. |

Shared transport supports initialization, tool listing/calling, JSON-RPC responses, stdio framing detection, tool metadata and normalized tool results. The shared boundary validates calls against the **registered advertised schema** before invoking handlers.

`ToolRegistering.register(...)` registers one tool. `WorkflowToolsRegistering.register_all()` registers the dedicated workflow set. `FlowEngineApplication.run()` registers before running transport; construction does neither. Registration failure prevents serving.

Do not copy inactive pipeline flow registrations as the canonical contract. The active dedicated registration is `mcp-server/flow_engine/flow_tool_registration.py`.

### 4.2 Workflow loading and composition

Public assets are packages containing `workflow.yaml`, identified through the workflow catalog. The engine supports explicit workflow paths, project workflows, bundled workflows, includes, child parameter mappings, reusable fragments, package-relative prompts/scripts/data/schema resources and published child outputs.

Workflow step order alone does not impose dependencies: `depends_on` defines a DAG. Loader checks include identities, dependencies, cycles, collisions, reference visibility and collection schemas. Includes retain local/declaration/execution identities and ownership instead of flattening all children into an ambiguous namespace.

Workflow-level and step-level conditions use the existing expression/condition machinery. `params`, step outputs, items, filters and child results resolve through typed runtime contexts. Missing references are errors, not invented defaults.

Execution and presentation are independent dimensions:

- `granular` versus `aggregate`: scheduling/submission grouping.
- `individual` versus `combined`: presentation of eligible work.
- Includes/groups can inherit or explicitly override these modes.
- Aggregation does not erase the DAG, applicability, rule identities or internal operation boundaries.

### 4.3 Step kinds

| Kind | Owner and behavior |
| --- | --- |
| agent | Calling model supplies declared outputs. Supports inline or file-backed prompt. |
| operation | Typed in-process server capability; inputs and outputs come from the operation registration. |
| command | Server invokes an allowlisted shell executor; stdout must be one valid declared-output JSON object. |
| script | Server invokes a package script/executor/arguments; legacy command-array form also exists. |
| delegate/session | Configured child model sessions; bounded fan-out and source-ordered results. |
| delegate/subagent | Caller is instructed to use an isolated child flow and supply its outputs. |
| metric/exception | Review-rule steps; engine-generated contracts. Collection-backed metrics run internally, while other supported assessments may be model-owned. |

Defaults include three attempts per ordinary step and four parallel session delegates. Commands/scripts have explicit timeout and executable allowlist behavior. Do not infer new trust or execution policy from a script suffix.

### 4.4 Persistent execution and recovery

Each run retains its workflow snapshot, parameters/metadata, append-only events and derived review results. Main-session active-run selection and explicitly addressed isolated runs are separate. Isolated runs live below the `subagents` run namespace and do not require a main active pointer.

Replay reconstructs completed/running/skipped instances, conditions, attempts, rejections, successful transition counts and metric derivations. Persistent submission mappings allow flat addresses to survive retries and reconstruction. Lock/active-run handling and administrative lock-clear capability exist internally; they are not extra advertised workflow tools.

Partial submissions retain accepted independent results. Dependent outputs cannot be accepted when their producer is missing or invalid. Malformed envelopes/unknown addresses are rejected before accepting any part of that invalid envelope. Per-assignment invalid contents may coexist with already accepted independent work; recovery must accurately state what was saved.

`max_turns` limits successful externally submitted engine transitions; it is not the model-response count. Failed attempts have separate bounded accounting. Internal operations, skips and calculated metrics are drained without an LLM submission.

### 4.5 Deterministic source analysis

The input can be a repository file or exact prospective text with a virtual destination. An unwritten target is supported; do not require writing it to its destination to inspect it.

The implemented language-specific syntax analyzer is Swift, using Tree-sitter-backed parsing. Generic source/file abstractions and whole-document handling exist, but do not claim equivalent semantic coverage for every language.

Analysis retains:

- Canonical source identity, exact text/snapshot and content hash.
- Parse completeness/limitations and recoverable diagnostics.
- Ordered units and members, names, kinds, signatures and inclusive line spans.
- Scoped declarations and lexical ancestry, modifiers and source-local identities.
- Imports, executable calls, type-inspection sites and technology/tag detections.
- Relationships, conformance/inheritance ownership and requirement-to-implementation matching.

Authoritative facts come from code analysis. Classification choices come from the model and are bound back to those facts before scoring.

Swift implementation must account for UTF-8 parser byte offsets versus UTF-16 semantic-protocol positions and inclusive line spans. Do not equate Swift String indices, byte offsets and LSP character positions.

### 4.6 Semantic provenance and repository fallback

Type inspection tracks three roles independently: **value binding**, **declared contract** and **destination type**. Ownership has distinct `developer`, `external`, `excluded` and `unknown` outcomes. Unknown provenance is not evidence of external ownership or compliance.

The current semantic path has a parser decorator that ensures a batch session is ready, then delegates to the underlying parser. The SourceKit service initializer performs initialization, opens the exact prospective document buffer and waits for the bounded build-system synchronization request. It does not rely on a fixed sleep or intentionally write the prospective destination file.

Typed initialization/open/synchronization parameter models and separate construction collaborators exist. SourceKit document factories construct dependencies; readiness orchestration lives in the initializer/decorator path.

`RepositoryFallbackInspectionParser` preserves verified primary facts and fills unresolved roles through repository enrichment after missing semantic evidence or recognized provider unavailability. It does not turn every arbitrary provider exception into a successful fallback. It preserves inspection identity, limitations and attempt diagnostics.

Swift package/compiler context can improve semantic resolution, but a `Package.swift` must not become a universal requirement for inspecting source-only projects. Repeated read/cache reuse and larger-repository fallback performance were raised but are not proven resolved by the latest prompt work.

### 4.7 Search and repository reuse

Search combines deterministic name components and model-generated semantic terms, scopes to the project/selected context, normalizes candidates and presents metadata. Candidate selection must account for the supplied candidate identities. Source reading and semantic reuse/duplication classification are distinct stages.

DRY candidate assessments classify reuse and implementation duplication independently, with separate evidence and scoped exceptions. A name/signature/conformance relationship alone is not implementation duplication. A protocol's conformer is not automatically a replacement for the protocol.

Source snapshots/candidate identities and strict project containment are important boundaries. Do not expand a selected fixture search to the whole development repository or follow escaping paths merely to find a match.

### 4.8 Review preparation and applicability

`review.prepare` normalizes one explicit review target into its file, ordered units and source context. `context_sources` supply surrounding/prospective code; being supporting context does not automatically make a file a reviewed subject.

Rules have file or unit scope and eligibility based on language, unit kinds, tags/technology and authored conditions. A file-level rule must not be counted once per class. An ineligible rule and an omitted eligible rule are different outcomes.

Project policy supports rule enablement and records an effective plan. The YAML reference documents a gap: metric enablement/replacement scoring information can be recorded without being fully applied during executable-step materialization. This was not re-tested here; treat effective-policy execution as an open compatibility decision, not a fully working feature.

### 4.9 Classification, metrics, evidence and severity

The model normally provides categorized records, booleans, relationship choices and source evidence. Server-owned YAML/scoring derives values and severity.

Implemented deterministic operations include filtered counts, distinct counts, minimum/maximum projections, ratios with defined empty/zero-denominator behavior and connected-component calculations over pairwise relations. Co-located metrics can reuse classifier outputs. Use the actual authored reducer semantics, not inferred arithmetic.

Metric identity includes both `metric_id` and `observation_id`; one metric can have multiple independently named observations. Derivation records preserve source references, matched/excluded/distinct/numerator/denominator indexes, conditions and component evidence.

Human reasoning/evidence belongs to classification assessments. Counting/index mechanics belong to `derivation`. Empty-array fallback reasoning is necessary and distinct from fabricating a violation. An unavailable measurement is explicit, with a reason; it must not silently become a measured zero or COMPLIANT result.

Rule results include rule instance identity, source provenance, MCP scoring authority, exception decision, measured metrics and unavailable metrics. Overall review results preserve ordered rule results and severity. Empty/no-evidence review results are not sufficient proof of a compliant review.

### 4.10 Legacy health check

Legacy mode remains implemented and selectable. It loads documentation/rules, can search, submits per-principle findings, receives deterministic scoring, loads fix guidance and submits suggested fixes. `load_fix_for_violation` and `submit_fix` after finding submission are legitimate legacy behavior; an earlier test incorrectly rejected that follow-up and was corrected.

Health-session submissions must belong to the requested audit context. `RequiredHookContextLoader` rejects missing, malformed or unowned context before findings are persisted. The original bug accepted an incorrect directory, so the hook later found no submission. Do not repair this by copying findings between audit directories or trusting a global current-review pointer.

Legacy mode and workflow mode have different lifecycle/tool contracts. A flow child must not be forced to call legacy `submit_batch_findings` to satisfy a Stop hook.

### 4.11 Hooks and client execution

Packaged hooks include SessionStart, Stop, code-agent SubagentStop testing checks, MCP/tool tracking, post-write plan splitting, pre-write review, shell-write prevention, JSON validation and permission handling. Several skill-driven instructions/agents are archived under `.disabled`; their existence is not evidence of active replacement workflows.

Codex child sessions use explicit inline MCP configuration, selected tools, configured output budgets and isolated execution. Because the launcher uses `--ignore-user-config`, required hooks must be explicitly supplied. Current workflow children register the existing Stop entry point with the current executable, absolute script path and isolated `--run-id`.

Stop checks the bound isolated run even on repeated attempts with `stop_hook_active=true`. Invalid explicit targets block rather than selecting another run. Retry exhaustion remains bounded. The parent separately verifies terminal completion after the child exits.

One configured `[llm].tool_output_token_limit` defaults to **500,000**, from `mcp-server/defaults/constants.py`. Codex receives global tool output limit, per-enabled-tool output limits and direct namespace selection. The launcher also sets code mode disabled. Saved runs nevertheless contain a functions/exec call; do not infer universal absence of wrappers from that flag. Claude's bare launcher receives the same configured budget through `MAX_MCP_OUTPUT_TOKENS`. A code-mode wrapper can have its own output cap; outer MCP metadata/budgets alone do not prove every layer is untruncated.

Claude and local strategies exist. The recent Stop run-binding implementation is Codex-first; its compatibility adapter preserves other launchers. Recent live evidence is Codex-only, not a new Claude/local validation claim.

### 4.12 Apple developer tooling and documentation

The Apple endpoint detects Tuist first, then workspace/project/Swift package context. Build/test/lint execution, log retrieval, test failure extraction, source-location output filtering, test result bundles and watchdog/crash/stall handling exist. Raw logs are persisted; filtered console summaries are not the full record.

The docs endpoint supports rule activation/loading, tags, design patterns, legacy severity scoring and violation-specific fix guidance. Preserve advertised contracts separately from old internal functions. Broad spec-authoring, architecture planning and standalone coding replacements remain migration gaps despite archived skills and aspirational architecture diagrams.

## 5. Public workflow inventory

There are 24 `workflow.yaml` files under `workflows/`, including private child workflows. That count does not mean 24 independently advertised root workflows or 24 recently validated live features.

| Family / workflow | Current capability and identifiers |
| --- | --- |
| `solid-gate-on-write` | One exact prospective target; includes aggregate file review. |
| `solid-file-review-aggregate` | `review.prepare`, eligible `rules: all`, compatible aggregate execution plus combined presentation. |
| `solid-file-review` | Same normalization and canonical rule inclusion without that aggregate wrapper. |
| `solid-review` | Caller supplies one explicit file/text target; context_sources is empty at this public capture entry point. |
| `code-smells` | File-scope CS-1 static logic, CS-2 declaration grouping, CS-3 inline types. |
| `frontmatter` | File-scope FM-1 missing blocks, FM-2 names, FM-3 categories, FM-4 stacks, FM-5 semantic description quality. Most facts are mechanical; description quality is model-classified. |
| `srp` | SRP-1 actions, SRP-2 variable/cohesion groups, SRP-3 stakeholder concerns. |
| `ocp` | OCP-1 sealed variation/behavior selection, OCP-2/OCP-3 dependency observations and authored exceptions. |
| `lsp` | Type inspections, concrete inheritance and unsupported contract behavior. Current YAML contains LSP-1 through LSP-4; a relationship-review child supports contextual checks. |
| `isp` | Exposed interface width, responsibilities and stakeholders. Current YAML metric IDs are ISP-1, ISP-3, ISP-5, not the legacy metric set. A candidate-review child also exists; existence does not prove every child is exercised by the current parent. |
| `dry` | Repository reuse and duplicate locations plus within-unit duplicates. Current scored metrics are DRY-1/DRY-2. DRY-3 was deliberately sunset; do not restore it silently. Candidate-review child separates source inspection and classification. |
| `unit-testing` | Swift file-scope parent including TEST-1 through TEST-6. |
| `swiftui` | SUI-1 through SUI-10, source facts plus classifications. |
| `structured-concurrency` | SC-1 through SC-6; external schema resources are public dependencies. |
| `ui-testing` | File-scope UITEST-1 through UITEST-5. |

### Unit-testing workflow status

Current source supersedes older test-workflow handovers, some of which contain obsolete fixture paths and TEST-1 field names.

| Rule | Current classifier contract |
| --- | --- |
| TEST-1 | Test purpose UNIT/INTEGRATION/UI/UNKNOWN plus performance flag. State sources TEST_INSTANCE_PROPERTY/STATIC_OR_GLOBAL/SINGLETON/EXTERNAL_RESOURCE; violations SHARED_MUTABLE_STATE/TEST_PROPERTY_NOT_RESET/SINGLETON_ACCESS. One record per state source; compliant sources can have an empty violation list. |
| TEST-2 | Logic kinds/purpose; phase structure; assertion problems MISSING/VACUOUS/INTENT_MISMATCH/DECOMPOSED_MODEL; waiting; organization/support placement. Mock-only self-checks stay here, not as a separate TEST-4 signal. |
| TEST-3 | Test naming signals and suite naming consistency, in separate classifiers. |
| TEST-4 | UNIT versus INTEGRATION scope; UNNECESSARY_DOUBLE, PARTIAL_SUT_MOCK, INTERNAL_CALL_VERIFICATION, MOCKED_INTEGRATION_COMPONENT. Preserve real behavior inside intended integration scope. |
| TEST-5 | REPEATED_INLINE_SETUP, COMPLEX_INLINE_SETUP, REPEATED_TEST_FLOW. |
| TEST-6 | SWIFT_TESTING/XCTEST/MIXED/NONE and scoped UI allowance. |

`classify_test_dependencies` was intentionally removed. Singleton checks cover production and test-defined singletons. Mutability cannot be inferred solely from `let`/`var`. Fresh suite instances recreate their own instance properties but do not reset external/static state. A prior actual XCTest lifecycle experiment showed separate test-case/ledger instances per test; do not reintroduce the incorrect blanket claim that instance properties always leak across test methods.

There are 31 neutral fixture entries under the current unit-testing fixture directory, including multi-file folders. This checkpoint does not claim all 31 passed every current classifier live. Preserve user-approved distinctions and review saved outputs before changing expectations.

## 6. Actual MCP contracts to preserve

### 6.1 Public flow calls

`flow_start` takes required `flow`, optional `params`, optional `isolated`. It returns current work or a terminal/error outcome. The active `flow_start` outer schema was not globally closed by the argument-validation fix.

`flow_next` currently takes optional `outputs` and optional `run_id`; its **outer argument object is closed** (`additionalProperties: false`). Omitted outputs and the ordinary main-run omitted-ID behavior have compatibility coverage. Isolated runs require the explicit ID today; the child MCP is not yet implicitly run-bound, even though its Stop hook is.

When direct callers use nested aggregate outputs:

```json
{
  "run_id": "<isolated run ID>",
  "outputs": {
    "<returned item label>": {
      "<returned workflow alias>": {
        "<returned local step ID>": {
          "<declared output name>": "<schema-matching value>"
        }
      }
    }
  }
}
```

Ordinary non-aggregate steps use their returned instance address rather than inventing the aggregate nesting.

### 6.2 Existing flat format: do not confuse identities

The existing flag is `flow_submission_format = "flat_array"`; default is `nested`. Selection and assigned addresses persist in run metadata, so changing configuration does not reinterpret an existing run.

```json
{
  "run_id": "<isolated run ID>",
  "outputs": {
    "submissions": [
      {
        "id": "<returned assignment ID>",
        "result": {
          "<declared output name>": "<schema-matching value>"
        }
      }
    ]
  }
}
```

`id` is a **pending step-assignment address**, commonly `a1`, `a2`, etc. It is not inherently a source inspection ID, declaration ID, model turn or run ID. The server stores its mapping to the original step instance. When that step classifies an inspection/member, the assignment indirectly identifies that inspection/member. The model must use the supplied address; it must not generate one.

The `result` is the original complete named-output object. Flat mode does not change the classifier's payload fields. Unknown/stale/unpresented IDs, duplicate IDs and malformed envelopes are rejected without accepting that invalid envelope. Accepted partial assignments remain saved.

The proposed `results: [{target, workflow, outputs}]` draft is **not supported** by this implementation. Generic schemas and descriptions did not require inventing that protocol. Preserve/reuse the existing flat mechanism unless a separately approved migration deliberately replaces it.

### 6.3 Validation layers and recoverability

1. Registered outer MCP argument schema: malformed arguments return `isError: true` with text beginning `Rejected:`. It identifies invalid paths, expected schema and correction instructions, and states the handler was not invoked. Workflow event bytes remain unchanged for this boundary rejection.
2. Submission envelope/address validation: exact current addresses and structural mapping, no automatic field relocation or partial-envelope salvage.
3. Named-output schemas and authoritative binding: complete records, correct identity coverage, valid declaration relationships and role compatibility.
4. Engine transition: accepted outputs persist, dependent work advances and calculated metrics/results are finalized.

Unknown tools retain their JSON-RPC error behavior. Genuine handler exceptions remain distinct from argument rejections. Original call metadata is preserved through decorators.

Recovery stays in the same child session and run. Do not start a replacement workflow merely because a submission was rejected. Feedback must distinguish nothing accepted from independent assignments already saved, supply the current expected shape and retain bounded attempts.

### 6.4 CS relationship contract

The model supplies relationship kind and declaration references. The binder looks up parser-owned declarations to validate them; `declaration.unit.kind` is source-analysis data, not a model claim.

- `implemented_contract`: contract is the subject; concrete implementation is related. Model submissions in the opposite direction represent valid Swift conformance semantically but violate this record convention.
- Concrete implementation targets must be class/struct/enum/actor, not protocol.
- Functions and callable-local types use `independent`.
- Related file-level types must have independent records; self-links, chains and cycles are invalid.
- Type declarations have `has_business_logic=false`; function judgments are separate.
- Preserve the currently tested multiple-cohesive-contract allowance unless explicitly changing rule policy. Reference-rule alignment remains separate.

Schema descriptions now explain the convention; silently relying on a Python-only semantic condition previously caused repeated rejection. The rewrite must expose required semantics to the model and still validate them deterministically.

## 7. Verification evidence: what is actually known

### 7.1 Historical offline results

The last recorded complete offline run for Stop enforcement passed **3,497 tests, 391 subtests, with four existing skips**, in 205.34 seconds. It covered all five normal test groups. Its log is `.solid-coder/.artifacts/test/stop-enforcement/offline-tests.log`.

The earlier MCP argument-validation checkpoint recorded 59 focused passes, all eleven boundary regressions, a complete 3,482-test offline run, and copied-package endpoint/hook startup checks.

The subsequent CS wording-only change recorded **38 passes and three subtests** for CS/declaration-binding behavior, a structural before/after proof excluding prompt/description annotations, and Ruff/whitespace checks. It did not rerun the whole offline suite afterward. Therefore 3,497 is historical evidence, not a November 9 fresh full-suite result.

Earlier copied-package smoke checked both client layouts' eight MCP endpoint instances, ten hook startups and invalid-config denial outside the repository with host Python. The Stop proof also used the actual installed Codex CLI against a scripted loopback provider, real MCP dispatch and real Stop process, without external inference/credentials.

### 7.2 Saved Codex live cases

Model profile: `testSupport/harness/models/codex.toml`, model `gpt-5.6-terra` at the time of these runs.

| Case | Result | Total tokens | Model turns | Seconds |
| --- | --- | ---: | ---: | ---: |
| Production-child Stop, Nov 7 | Passed; denial then same-session completion | 84,922 | 6 | 28.010 |
| Legacy fixture-1, Nov 7 | Passed; violating write denied | 199,488 | 5 | 304.111 |
| Legacy fixture-2, Nov 7 | Passed; compliant write allowed | 114,714 | 4 | 78.097 |
| Aggregate fixture-1 baseline, Nov 7 | Failed; incomplete review denied | 751,143 | 9 | 402.651 |
| Aggregate fixture-2, Nov 7 | Failed coverage assertion; completed/allowed | 149,759 | 6 | 107.027 |
| Aggregate fixture-1 after CS guidance, Nov 8 UTC artifact | Passed; completed/denied | 552,712 | 7 | 413.908 |

The last row is one additional authorized comparison, not another complete sweep. It does not resolve the fixture-2 gap. Artifact date labels are UTC; the Nov 8 UTC comparison began on Nov 7 local time.

The post-CS run persisted one `run_completed`, five aggregate phases/successful engine transitions, 208 completed steps, 157 skipped steps, 51 scored observations and 14 rule results. It made five `flow_next` calls and one functions/exec source-reading call. No step rejection/failure events or Stop intervention were observed in that run.

All shown cases had no reported capture errors. Earlier inspection found no captured truncation markers. That is evidence about those saved outputs, not a universal client-size guarantee.

### 7.3 Metrics accounting

Reported totals include cached input. Do not add cached input again; it is a subset of input. Distinct positive cumulative token-usage updates determine the harness's model-turn count. Engine `turn_counted` events and tool-call counts are different measures.

Case timings include case execution/cleanup; they are not pure inference latency or code-analysis-only timings. Currency cost cannot be inferred directly from total processed-token ratios.

Legacy fixture-1 input: 187,218 tokens, of which 141,056 cached; output 12,270. Post-CS workflow input: 536,108, of which 440,576 cached; output 16,604. About 85% of the extra processed tokens were cached input. Workflow used fewer tokens than its failed baseline but was not faster in elapsed time.

Legacy also loaded fix guidance and submitted fixes. Equal gate decisions do not establish equal work or equal finding quality. The primary target and six staged Swift support files matched across the compared legacy/workflow fixture-1 runs, but findings were not independently established as ground truth.

## 8. What works, what is broken and what is only unproven

| Area | Current evidence/status | Do not claim |
| --- | --- | --- |
| Shared MCP argument boundary | Implemented; regressions cross production registration and byte transport. | That arbitrary malformed inner classifications are accepted or auto-corrected. |
| Closed active flow_next schema | Implemented; invalid keyword rejection replaced Python argument failure. | That inactive pipeline definitions control the dedicated endpoint. |
| Same-run recovery | Implemented and exercised offline; saved live CS baseline showed why semantic feedback matters. | That every classifier/address rejection is now impossible. |
| Explicit Codex Stop enforcement | Offline real-client proof and explicit live test passed. | That every backend has the new bound launcher or that parent checks can be removed. |
| Aggregate violating fixture after CS guidance | One complete passing live result. | That all findings are true or the full gate suite is green. |
| Aggregate compliant fixture | Completed and allowed, but ISP coverage assertion failed. | A clean successful all-family comparison. |
| Legacy deny/allow | Saved live tests passed. | That legacy findings are a correctness oracle. |
| Source-only provenance fallback | Implemented; focused earlier evidence exists; verified store binding appears in fixture assertions. | Complete arbitrary-project/larger-repository resolution or optimized read counts. |
| Repeated instructions | Unresolved presentation problem. | That new template/binding rendering was implemented. |
| Human evidence in derived metrics | Implemented for many collections; some saved metrics still show fallback/no-assessment text. | Uniform propagation of classifier evidence across every rule. |
| Generic ideal results envelope | Draft only, incompatible with actual MCP. | A ready-to-run replacement protocol. |
| Root inputs schema | YAML reference documents it as not decoded/enforced. | That root inputs declarations reject malformed params. |
| Policy metric overrides | Effective plan records settings; runtime materialization gap documented. | Executed thresholds always reflect policy replacements. |

### 8.1 Aggregate overhead and presentation

The saved first aggregate instruction was 81,308 characters. A later candidate batch was 163,816 characters: approximately 112,423 instruction/assignment characters plus 51,393 schema characters. That batch requested 28 DRY candidate assessments and two LSP relationship reviews. The DRY classification definition appeared 28 times. Context then remained in subsequent requests.

Current bound equality checks workflow, step, fully rendered prompt and outputs. Different unit names/candidate bindings therefore form separate full-text groups. This strict check was added to prevent losing different candidates' paths/targets; loosening it would reintroduce that defect.

The desired correction is presentation-level separation: common workflow instructions once, one applicability list, and necessary per-assignment source facts. The matcher’s full-bound-instruction comparison and the duplication problem are distinct concerns. Use existing authored-step/presentation models, not another parallel renderer/model hierarchy.

### 8.2 Fixture scope and ISP

The live runner reviews one prospective primary file. The compliant fixture extracts protocols/components into support. ISP applies to protocols/extensions, so those support-only components can be available as context without being reviewed. A test insisting on seven families exposes the mismatch.

SPEC-076 records fixture parity/full-review coverage as a **draft**, with historical counts that may predate current fixtures. A previous implementation expanded default cases into reviews of every supporting source, causing dozens of hook calls and large runtimes. The user rejected that. Preserve the restored four-request gate contract; do not revive that expansion or delete ISP expectations to hide the gap. How to achieve representative compliant coverage within the intended contract needs an explicit decision.

### 8.3 Findings and expectation quality

The current fixture-1 expectation checks selected outcomes (CS-2, LSP-3, provenance and DRY observation shape) rather than every semantic classification. A passing case is not a complete oracle for all 51 metric observations.

An unreviewed saved example classified already-used storage/formatter collaborators as PARTIAL reuse candidates, contributing to a higher DRY count. That is a concrete question for source/rule review, not automatically a true new violation. Some saved metrics publish `No model assessment was supplied` and computation-source fallback text instead of the classification reasoning that motivated them.

The user requires fixture source, actual submitted JSON, current expectations and proposed source-justified expectations to be reviewed together. Never change expectations to whatever the model returned or require exact prose where semantic evidence is the intended contract.

## 9. Contracts for a Swift replacement

Preserve externally relied-on behavior deliberately. Fixing a known defect is not a requirement to reproduce the defect; document the intentional compatibility break instead of quietly changing semantics.

### 9.1 Essential invariants

Engine-level contracts come first: workflow definitions and parameters; typed task/output contracts; dependency/condition/iteration semantics; server-owned progression; durable run identity/replay; bounded retries; and equivalent execution behavior through MCP or a CLI/session driver. Neither driver should implement its own scheduler, validation semantics or completion rules.

The source-review invariants below apply when implementing that consumer on top of the engine:

1. Analyze the exact proposed buffer at its intended path, including unwritten files; preserve supporting context and project containment.
2. Separate deterministic parser/provenance facts from model judgments and deterministic scoring.
3. Distinguish run identity, step definition, step execution instance, submission assignment, declaration, member, inspection and metric observation identities.
4. Retain explicit applicability and file/unit scope; do not review support implicitly or count file rules repeatedly per unit.
5. Preserve scheduler dependencies, conditional deferrals and internal operation boundaries under aggregation.
6. Validate advertised MCP arguments before invocation, with actionable non-mutating outer rejection.
7. Validate output records and identity coverage against authoritative analysis, not just JSON shape.
8. Preserve partial acceptance and same-run correction without losing saved independent work.
9. Bound attempts/timeouts and check completion through persisted state, not the child's final text.
10. Preserve Stop enforcement for the exact isolated child run, including repeated premature stops and invalid-target handling.
11. Preserve deterministic metric semantics, named observations, scoped exceptions, unavailable outcomes, evidence and derivations.
12. Keep legacy and workflow tool/lifecycle contracts separate while both are supported.
13. Carry one configured output limit through each client adapter and wrapper layer; capture truncation/missing output explicitly.
14. Preserve subprocess failure/timeout/partial-output capture and immutable child configuration; do not leak test environment into the parent or Git identity.
15. Persist enough information for state reconstruction and audit; make retention an explicit policy rather than assuming artifacts are ephemeral.

### 9.2 Domain/value types worth preserving

These are conceptual value boundaries, not a demand to port every Python class one-for-one:

| Boundary | Required information |
| --- | --- |
| Workflow definition and run | Catalog/resource identity, supplied parameters, step DAG, conditions, iteration, execution/presentation modes, attempts and terminal status. |
| Driver request/response | Current engine-selected task instructions/schema, execution address, submitted named outputs, rejection feedback or terminal result; independent of MCP framing or a particular model CLI. |
| LLM session execution | Backend/session identity, prompt/context, permitted capabilities, output budget, continuation/termination and captured results. |
| Prospective source / repository snapshot | Exact text, canonical/virtual path, content hash, contextual sources. |
| Analysis result | Completeness, diagnostics, ordered units/declarations/members, calls, technology evidence and source spans. |
| Semantic inspection | Site identity, operand/expression, value/contract/destination provenance, verification and limitations. |
| Authored workflow step | Definition identity, dependencies, operation/output contracts, prompt and resource ownership. |
| Pending execution assignment | Run-scoped address, original step instance, target and only required model-visible analysis. |
| Classifier record | Subject reference, signal/category values and grounded reasoning/evidence. |
| Metric observation | Metric and observation identities, measured value, severity or explicit unavailability, human assessment and deterministic derivation. |
| Rule/review result | Rule identity, scope/source provenance, exceptions, measured/unavailable observations and overall gate outcome. |
| Client session evidence | Exact task input, tools/arguments/results, child session/run correlation, usage, turns, elapsed time and capture failures. |

Swift Codable models/enums can express these boundaries, but JSON Schema remains a separate model-facing contract. Preserve semantic descriptions on the fields the model fills. Classification enums describe categories; request-specific filenames/classes/member lists are data, not schema enums or per-target schema definitions.

### 9.3 Prompt and input contract

The intended layout is shared instructions grouped by workflow, then **one** target-to-workflow assignment section, one submission direction and the JSON schema at the end. No repeated applicability sections under every task; no dumps of `params.*`, `steps.*` or `item.*` variable bindings.

For the later source-review consumer, the model still needs real analysis data. Its preparation boundary inside the workflow is:

```text
fixture/prospective buffer + full project context
  → actual review preparation/source operations
  → selected declarations, members, inspection facts and pending assignments
  → compact model-visible input + generic output schema
  → model result
  → existing submission mapping and deterministic validation/scoring
```

Do not substitute a static source-only prompt for the analysis-fed request when evaluating performance. Do not remove source facts just because their existing rendering is verbose. Present necessary facts cleanly and preserve correlation internally. A smaller but under-specified prompt is not a valid optimization.

Use existing flat `submissions` if that solves addressing. Its generic `id`/`result` schema does not require hardcoding current IDs as enums. The supplied assignment manifest and server validation establish which IDs are valid. Preserve the original named outputs, declaration/member references and analysis facts too; changing only the envelope does not make a renamed payload compatible.

### 9.4 Test and package contracts

- Reuse one parameterized health-check runner and fixture-owned expectation mappings; no suite per rule/model.
- Four default gate requests: legacy/workflow × violating/compliant. Each submits one exact write; support files are context.
- Fifth default Codex case verifies Stop directly and causes no pre-write review.
- Model profiles are explicit; Claude must not run accidentally when credits are unavailable.
- Individual workflows, protocol debugging and benchmarks are opt-in; workflow review debug execution uses the canonical aggregate wrapper.
- Every live result reports usage, model turns, elapsed time and artifacts, including failures and missing capture.
- Source fixtures are neutral `fixture-n` cases; multi-file cases stay in their own directories. Tests mirror production owners; support belongs under root `testSupport/`.
- Public workflow/runtime code cannot depend on testSupport, local artifacts or developer absolute paths.
- Replay both native tool events and code-mode events using typed readers; do not mistake valid/rejected/failed/unanswered tool calls for the same outcome or execute arbitrary transcript JavaScript to parse it.
- Inspect actual copied/installed package contents and host startup. Git ignores and hook exclusions are not packaging guarantees.

The current package-copy allowlist includes plugin manifests, `.mcp.json`, agents, hooks, runtime, references, runtime requirements, skills, spec-driven-development and workflows. It excludes tests, testSupport, `.claude/docs` and generated artifacts. A Swift package must explicitly include needed workflow resources/schema files and preserve executable launch behavior outside the development checkout.

## 10. Rewrite order: finish the general flow engine first

The user's priority is the workflow engine and its control over LLM work. A source-review classifier is a later consumer, not the first required vertical slice. This section records that priority; it does not authorize implementation.

### Stage 1: engine behavior, independent of source review

1. Establish workflow definition/resource loading, run parameters and typed step/output contracts.
2. Implement dependency/condition/iteration resolution and stable definition, execution and submission identities.
3. Execute registered operations/commands/scripts and return engine-selected model tasks at the correct boundaries.
4. Validate named outputs; retain accepted work; return actionable correction instructions; bound attempts and terminate deterministically.
5. Persist state/events and prove reconstruction, resumption and isolation between runs.
6. Support granular and aggregate execution with correct dependencies and shared workflow presentation. Do not require the review rule catalog to demonstrate those features.
7. Characterize with small generic workflows using scripted model responses and deterministic operations. Prove the engine controls the full start → task → submission → validation → next/terminal loop.

### Stage 2: choose and prove the driving surface

1. Provide MCP access to the same engine so a caller session follows engine-selected work through flow_start/flow_next.
2. If CLI-driven sessions are selected, implement a CLI driver around that engine and existing model-session abstractions. It launches/continues sessions and returns their outputs; it does not duplicate workflow logic.
3. Preserve explicit model configuration, session/run correlation, capability selection, output budgets, timeout handling and evidence capture.
4. Integrate applicable Stop/completion enforcement and prove it using scripted/loopback clients before external inference.

The runtime is shared regardless of whether one or both drivers are implemented initially. The first driver to ship, CLI session continuity policy and coexistence strategy remain explicit design decisions.

### Stage 3: migrate review capabilities onto the working engine

1. Add exact prospective-source and semantic/repository-analysis operations.
2. Feed actual analysis into generic model-classification steps; establish source-justified expected records.
3. Add deterministic metrics, evidence derivation, exceptions and explicit unavailable results.
4. Connect the single-write health gate and migrate rule families incrementally.
5. Address compliant-fixture coverage and compare legacy/workflow behavior without multiplying default hook requests.

Core engine characterization includes invalid submission without mutation, wrong/stale/duplicate address, partial retry, dependent-producer failure, conditional/collection deferral, aggregate boundaries, internal executor failure, attempt exhaustion, run isolation and resume after reconstruction. Driver characterization adds same-session continuation, premature-stop handling, client budgets, transcript capture and packaged startup.

Review characterization later adds cold semantic startup, unwritten cross-file resolution, bounded fallback, relationship endpoints, grounded classifications, deterministic scoring, allow/deny behavior and the support-only coverage gap.

Decisions still needed before implementation: engine compatibility scope; which driving surface to deliver first; Python coexistence/bridge; persistence migration; CLI/session lifetime and distribution strategy. Semantic provider interfaces, compact source correlations and compliant-fixture coverage are later review-consumer decisions. Do not silently make these while translating classes.

## 11. Artifact and source map

### Canonical current implementation references

- `mcp-server/flow_engine/{flow_tool_registration,application_factory}.py`: active flow surface and assembly.
- `mcp-server/transport/mcp_server_factory.py`, `mcp-server/tool/`: shared RPC validation/metadata/handling.
- `mcp-server/harness/`: executable workflow loading, scheduling, iteration, aggregation, submissions, metrics, persistence and replay.
- `mcp-server/health/workflow_health_checker.py`: parent start → child → authoritative completion/outcome sequence.
- `mcp-server/health/configured_health_checker_factory.py`: legacy/workflow selection.
- `mcp-server/source/`, especially `analysis/provenance/`: exact-source facts, semantic sessions and fallback.
- `workflows/gates/` and `workflows/review/`: canonical public YAML and private children.
- `testSupport/integration-tests/hooks/write-gate/`: paired fixtures, support and owning expectations.
- `testSupport/harness/live_review/`, `live_selection/`, `session/`, `codex_protocol/`: shared execution and evidence.
- `scripts/release-smoke.py`: actual copied-package boundary and startup probes.

### Saved comparison evidence

- Legacy violating: `.solid-coder/.artifacts/test/codex/e2e/gate/legacy-deny-nested/20261107T162645Z-39b9466d`.
- Legacy compliant: `.solid-coder/.artifacts/test/codex/e2e/gate/legacy-allow-nested/20261107T163149Z-b296730b`.
- Aggregate baseline failure: `.solid-coder/.artifacts/test/codex/e2e/gate/workflow-deny-nested/20261107T163343Z-2ba4aae4`; run `0999b0c14030427896c648a18e59ae2a`.
- Aggregate compliant coverage failure: `.solid-coder/.artifacts/test/codex/e2e/gate/workflow-allow-nested/20261107T164025Z-389eb8d0`.
- Post-CS aggregate pass: `.solid-coder/.artifacts/test/codex/e2e/gate/workflow-deny-nested/20261108T031522Z-eb06269a`; run `17452d5e9b204222bbd5aa716075a968`.
- Per-case machine-readable usage: `.solid-coder/.artifacts/test/live-cases/*/case-metrics.json`.
- Five-case summary: `.solid-coder/.artifacts/test/stop-enforcement/live-validation-20261107.json`.

These artifacts are ignored local development data. They are not guaranteed to exist after checkout/cleanup or on another machine. Preserve needed captures deliberately before discarding the Python tree.

### Abandoned prompt/experiment artifacts: DO NOT RUN

Directory: `.solid-coder/.artifacts/test/aggregate-instruction-review/`.

| File | Actual status |
| --- | --- |
| `original-request.txt` / `.md` | Saved original input, with a prettified-schema view. Historical evidence, not the desired prompt. |
| `original-schema.json` | Saved original nested schema with concrete request addresses. |
| `original-submission.json` | Actual first flow_next arguments from the post-CS run. Model output, not correctness expectations. |
| `ideal-request.md` / `ideal-schema.json` | Unapproved generic `results` draft. Schema syntax/reference checks passed; server compatibility, source analysis completeness and semantic expectations did not. |
| `proposed-request.md` | Superseded draft now redirects to the ideal draft; old template-dump presentation was rejected. |
| `experiment-prompt-preview.md` | Stale: prepared before the latest generic-envelope corrections. Not guaranteed to match the current ideal draft. |
| `run_ideal_prompt.py` | Unexecuted diagnostic script. DO NOT RUN. It starts the normal nested flow and substitutes the incompatible static draft; it does not supply the complete fresh analysis/assignment input to the model. |

No experiment result, token number or model judgment exists for this ideal prompt. No approved expected artifact resulted from the user-guided draft review. Do not treat JSON Schema well-formedness or a missing-name scan as proof of a sound review contract.

### Related development documentation

- `handover-production-child-stop-enforcement.md`: implementation, historical root cause, offline proof and five-case live evidence.
- `handover-mcp-argument-validation.md`: eleven regressions and active registration split.
- `handover-review-recovery-rendering-fixture-coverage.md`: corrected single-write contract and rejected per-support-file expansion.
- `handover-spec077-3c-lifecycle.md`: client tool-budget/reader/harness work; later Stop/live handovers supersede older selection counts.
- `plan-aggregate-instruction-presentation.md`: paused design discussion, not an implementation mandate.
- `workflow-yaml-reference.md`: detailed authoring/runtime contract and documented limitations.
- SPEC-045 aggregate execution, SPEC-052 recovery, SPEC-064 provenance, SPEC-075 semantic workspace, SPEC-076 fixture parity and SPEC-077 client policy: related specifications with distinct completion states.

## 12. Configuration and release cautions

The configuration model defaults to workflow health checking and nested submission format. This checkout's `.solid-coder/config.toml` explicitly selects **legacy**, enables write review, uses Codex and sets a longer local timeout. Do not confuse project overrides with model defaults or test profile settings.

One budget defaults to 500,000 and hook timeout defaults to 1,200 seconds. User/project/local configuration merging and Git-boundary behavior exist; invalid config is a diagnostic failure, not implicit permission to bypass review. Preserve the actual effective settings in captures.

The broad active-pipeline registration inventory is not its advertised tool list. Likewise, disabled skills and migration specs do not establish implemented executable workflows. Runtime version, checkout manifest version and installed plugin version must be reported separately.

No plugin installation, release, staging or commit is authorized by this document. Do not run the five-case live suite or the abandoned experiment as a routine continuation. The user explicitly stopped this work and requested a handover for a controlled Swift rewrite.
