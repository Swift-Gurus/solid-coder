---
number: SPEC-077
feature: codex-session-tool-policy
type: bug
status: in-progress
parent: SPEC-050
blocked-by: []
blocking: []
---

# Preserve MCP tool selection and output budgets in Codex review sessions

## Problem and scope

At the original failure, the review factories supplied MCP configuration and allowed tool names, but CodexRunnerStrategy accepted allowed_tools without forwarding it. CodexMcpConfigArgumentBuilder translated server command, arguments and startup settings only. Consequently the Codex child received neither its MCP tool allowlist nor per-tool output budgets/direct routing. The group 3a checkpoint below records the completed launcher integration; transcript and standalone-session work remain pending.

For gpt-5.6-terra, Codex 0.164.0's catalog selects code_mode_only. Its outer exec result defaults to 10,000 tokens even when tool_output_token_limit is 500,000 and features.code_mode.enabled is false. Our CodexFlowContinuationInstructionBuilder also explicitly requests functions.exec. Merely adding configuration while retaining that continuation guidance is not a complete integration.

Implement through the existing child launcher and interfaces, splitting its responsibilities as described below. No alternative launcher, global tool registry, client fork, extra session TOML file, model-catalog override or model-written pragma. Follow the [execution plan](resources/ExecutionPlan.md). This revision is a design checkpoint: show it before further implementation. No live runs or prompt wording changes.

## Checkpoint — 2026-10-31

Group 3a is implemented and validated offline: the independent policy collaborators and configuration factory are assembled by CodexRunnerFactory; the replaced make_codex_runner function is removed; strategy forwarding and native continuation selection are complete. Existing execution, artifact, timeout and Claude behavior are preserved. The user approved the functional split and temporarily disabling review for the bounded wiring/consumer updates after review requested unrelated strategy and test-suite refactors. Review is restored and enabled.

Focused result: **93 tests passed, 4 subtests passed**. Ruff and scoped diff checks passed. One pytest warning reports an already-imported support plugin. The first focused run exposed an old factory-call mock assertion missing the now-forwarded selection and budget; that assertion was updated, with no classification expectation or fixture-source changes. Added process-boundary checks cover normalized aliases, native-only selection, unspecified selection and malformed/lookalike selectors. No live test sessions or prompt wording changes.

The user subsequently authorized the four default Codex live gate cases. All four captured sessions showed direct MCP calls and no tool-output truncation markers. Legacy fixture-2 passed; legacy fixture-1 denied correctly but failed its post-findings completion assertion. Both aggregate cases remained incomplete: fixture-1 retried three invalid aggregate addresses; fixture-2 supplied a classification item as an unexpected top-level flow_next argument. These failures are not evidence of truncation and were not fixed by changing prompts or expectations. See the execution plan for exact metrics.

Groups 3b (typed transcript support), 3c (standalone shared-session wiring) and the permanent loopback regression remain pending. SPEC-077 stays in-progress despite the observed live truncation improvement. There is no permission to disable review for reader changes. Further implementation requires the next explicit group instruction.

## Confirmed evidence

- Read-only CLI validation accepts enabled_tools, per-tool output_token_limit and direct_only_tool_namespaces; incorrect types fail configuration loading. --config/-c accepts key=value, not a TOML filename.
- A controlled offline experiment used the actual Codex 0.164.0 executable, the selected model's catalog, a local scripted Responses endpoint and a local synthetic MCP server. No external model requests were made.
- Both paths used global and MCP per-tool budgets of 500,000. Wrapped output reported 36,773 tokens, retained 815 of 3,000 row IDs and lost the middle sentinel. Direct MCP output retained all 3,000 IDs and beginning/middle/end sentinels without a truncation marker.
- enabled_tools exposed flow_next and excluded an unused tool. The direct request exposed namespace mcp__solid_coder_flow_engine with function name flow_next.
- This proves a controlled transport path, not real-model workflow completion or classification correctness. Focused launcher/continuation/transcript regressions now reproduce the missing wiring; converting the loopback experiment itself into permanent regression coverage remains a later plan step.

## Existing ownership and constants

| Owner | Responsibility |
|---|---|
| mcp-server/defaults/constants.py | The single DEFAULT_TOOL_OUTPUT_TOKEN_LIMIT = 500_000 definition. |
| LlmConfig and SolidCoderConfigLoader | Existing validated positive-integer TOML override and configuration precedence. |
| McpConfigProfile / McpConfigBuilder | Existing session profile and active server IDs, commands and arguments. |
| LegacyHealthCheckerFactory / WorkflowHealthCheckerFactory | Existing per-session allowed-tool selections. |
| MCP server registrations | Public exported tool names and schemas. |
| CodexMcpConfigArgumentBuilder | Translation into Codex-specific selection, routing and output-budget arguments. |

Tool identifiers are protocol contracts, not runtime defaults. Do not add tool names, qualified tool strings, namespace lists or profile allowlists to defaults/constants.py. Reuse the existing selections instead of copying them into the launcher. No new tool-name constants module or repository-wide identifier migration is proposed here. If identifier centralization is later needed, it belongs with the owning capability and requires a separate bounded change.

Derive namespaces and per-tool budget keys from the active server configuration and supplied selection. Keep these identities distinct:

| Identity | Aggregate gate example |
|---|---|
| Raw configured server ID | solid-coder-flow-engine |
| Existing qualified selection | mcp__solid-coder-flow-engine__flow_next |
| Codex namespace | mcp__solid_coder_flow_engine |
| Server-local tool name | flow_next |

The aggregate gate exposes only flow_next to its child: flow_start already executes server-side. General workflow clients may select flow_start separately. Legacy selections remain those already declared by the legacy factory; this bug does not change its review/fix protocol.

## Reuse audit

| Action / search terms inspected | Reuse / decision |
|---|---|
| Launch: launch, execute, run | CodexRunnerStrategy, CodexCommandBuilder, CodexPromptExecutor and CodexCommandExecutor. Move the existing make_codex_runner construction body into an instance factory; retain execution, capture, timeout and cleanup. |
| Select: allowlist, allowed_tools, enabled_tools | Existing factory selections and McpConfigBuilder profiles. Do not discover a second permissive list or enable every exported tool. |
| Translate: config arguments, serialize, namespace | Extend CodexConfigArgumentBuilding / CodexMcpConfigArgumentBuilder; reuse JsonDeserializing / JsonSerializing. Extract selection and formatting under health/codex/policy/; the builder renders their results. |
| Identify: tool name, qualified name, canonical namespace | McpToolCallReader strips server identity and reads transcripts; it is not a launch-policy parser. A dedicated selector resolves configured identities and rejects unknown/ambiguous references. |
| Match: regex, pattern, fullmatch | PatternMatching, FnmatchPatternMatcher and PathPatternMatcher implement glob semantics, not regex validation; do not reuse them with changed semantics. Inject compiled regex operations through typed callables, constructed at the factory boundary. No new generic regex framework. |
| Continue: continuation, native, deferred | Reuse FlowContinuationInstructionBuilding and NativeFlowContinuationInstructionBuilder for direct MCP sessions. Do not author another continuation builder. |
| Read evidence: transcript, completion, invocation | Reuse CodexToolCallEvent, CodexToolOutputEvent, CodexMcpResult, CodexOutputText, CodexTranscriptToolCompletionEvent, prompt/token models and Pydantic TypeAdapter. Extract normalization, failure classification and event collection from existing readers; retain their public purpose and historical formats. |
| Verify: command parity, capture, token usage | Existing command_fixture, process-boundary fixtures, offline session tests, shared live runner and LiveCaseMeasurements. No model/rule-specific live suite. |

## Proposed runtime split and interfaces

This runtime split is implemented in group 3a; the signatures below describe its contracts. Keep independent behavior separate; dependencies use existing protocols or typed callables. Do not add a nominal protocol merely to mirror a concrete class.

| Component | Existing/new and responsibility | Dependencies / construction |
|---|---|---|
| CodexRunnerStrategy | Existing; forwards session inputs. | Runner-construction callable supplied by select_strategy. Remove its default dependency on the module-level construction function. |
| CodexRunnerFactory | New instance factory replacing make_codex_runner; move its existing construction body, preserving all parameters. | Constructs existing executor/artifact/validator/logger/runner dependencies and obtains the config adapter from CodexMcpConfigArgumentBuilderFactory. select_strategy supplies factory.make to the strategy. |
| CodexCommandBuilder | Existing; constructs codex exec arguments. | Existing CodexConfigArgumentBuilding protocol plus model, MCP config, selection and budget values. |
| CodexMcpConfigArgumentBuilder | Existing; renders server registration, resolved allowlists, direct namespaces and tool budgets. | JsonDeserializing, JsonSerializing and callable interfaces for selection, namespace and TOML-key formatting. No regex validation inside the builder. |
| CodexMcpToolSelector | New; parses concrete selectors, resolves raw/normalized configured aliases and validates exposure. | Namespace-formatting and tool-name-matching callables. Returns per-server tool lists, including empty lists for unselected servers; None means unspecified selection. |
| CodexMcpNamespaceFormatter | New; formats one server namespace. | Injected invalid-character substitution callable; no selector or TOML-key dependency. |
| CodexConfigKeyFormatter | New; formats one TOML key segment. | Injected bare-key matcher and existing JsonSerializing for quoted keys. No server-selection dependency. |
| CodexMcpConfigArgumentBuilderFactory | New shared construction owner for the above adapter and policy collaborators. | Constructs compiled regex operations and existing JSON adapters once per assembled adapter. Reused by the runner factory and test-harness construction; owns no tool lists or budget constants. |
| WorkflowHealthCheckerFactory | Existing; supplies native transport guidance to direct MCP sessions. | Reuse NativeFlowContinuationInstructionBuilder through FlowContinuationInstructionBuilding; its wording stays unchanged. |

```python
# Callable interfaces; names below document shapes, not mandatory new files.
NamespaceFor = Callable[[str], str]
ConfigKeyFor = Callable[[str], str]
MatchText = Callable[[str], object | None]  # e.g. compiled_pattern.fullmatch
ReplaceText = Callable[[str, str], str]    # e.g. compiled_pattern.sub
SelectTools = Callable[[list[str], str], dict[str, list[str]] | None]

CodexRunnerFactory.make(
    model: str = "", timeout: int = 300, cwd: str = "", mcp_config: str = "",
    tool_output_token_limit: int = DEFAULT_TOOL_OUTPUT_TOKEN_LIMIT,
    allowed_tools: str = "",
) -> ClaudeRunning  # existing runner contract

CodexMcpNamespaceFormatter(replace_invalid: ReplaceText).format(server: str) -> str
CodexConfigKeyFormatter(is_bare: MatchText, serializer: JsonSerializing).format(name: str) -> str
CodexMcpToolSelector(namespace: NamespaceFor, valid_tool: MatchText).select(
    servers: list[str], allowed_tools: str,
) -> dict[str, list[str]] | None

CodexMcpConfigArgumentBuilder(
    deserializer: JsonDeserializing, serializer: JsonSerializing,
    namespace: NamespaceFor, key: ConfigKeyFor, selection: SelectTools,
)
CodexConfigArgumentBuilding.build(
    mcp_config: str, *, allowed_tools: str = "",
    tool_output_token_limit: int = DEFAULT_TOOL_OUTPUT_TOKEN_LIMIT,
) -> list[str]  # existing protocol extended with session policy
CodexMcpConfigArgumentBuilderFactory.make() -> CodexConfigArgumentBuilding
```

Factory construction follows the dependency order: compiled regex / JSON adapters -> independent formatters -> selector -> config argument builder -> command builder -> existing prompt executor -> existing runner. Business classes do not construct these collaborators. Direct standard-library calls belong at this construction/boundary layer. Existing timeout behavior remains unchanged.

```text
Hook or SessionDelegateRunner
  -> existing select_strategy + loaded config / existing factory tool selection
  -> CodexRunnerStrategy.make_runner
  -> injected CodexRunnerFactory.make
  -> existing CodexRunner / CodexPromptExecutor
  -> CodexCommandBuilder -> CodexConfigArgumentBuilding
  -> codex exec with existing registration + explicit session policy
```

The selector accepts exact configured raw IDs and their Codex-normalized aliases. Do not normalize an arbitrary malformed selector into a matching configured ID. Reject collisions before resolving a selection; validate unknown servers and malformed MCP selectors before any subprocess starts. Empty/unspecified selection preserves existing exposure; an explicit selection containing only native tools closes all configured MCP servers.

### Runtime files and consumers

- Add the five new runtime classes above beside their owners: runner factory under mcp-server/health/codex/; selection and formatting under its policy/ group; config-adapter factory beside the adapter. Keep one class per responsibility, without compatibility copies of the construction function.
- Update hc_runner_factory.select_strategy and CodexRunnerStrategy to supply/use the instance factory. Audit make_llm_runner and SessionDelegateRunner: they already route through this strategy and retain their existing selections and signatures; no alternate delegate launcher.
- Update tests/mcp-server/hooks/test_hc_codex_runner.py and testSupport/harness/session/command_fixture.py to use the construction owners rather than duplicating policy assembly. Preserve existing behavioral assertions.
- Preserve Claude's existing launcher and environment handling. No default budget or tool identifier moves.

For the current aggregate gate, generated settings include:

```toml
tool_output_token_limit = 500000
[features.code_mode]
direct_only_tool_namespaces = ["mcp__solid_coder_flow_engine"]
[mcp_servers.solid-coder-flow-engine]
enabled_tools = ["flow_next"]
[mcp_servers.solid-coder-flow-engine.tools.flow_next]
output_token_limit = 500000
```

These illustrate CLI -c key=value overrides, not a new config file. Values come from the loaded configuration. Keep --ignore-user-config and existing isolated authentication/artifact behavior. Add --strict-config for the exec launch where supported; it is not supported by codex mcp get.

Translate the concrete comma-separated selections currently supplied by our factories. Read is a Claude native tool, not an MCP tool; it must not appear in a Codex server's enabled_tools. This work does not claim to restrict Codex built-in shell/file tools. Unknown MCP servers, malformed selectors and normalization collisions must produce useful diagnostics before a model session starts; do not introduce wildcard semantics silently. For an explicit selection, emit a restrictive per-server list, including an empty list for an unselected configured server. Unspecified selection on existing non-gate callers must not accidentally become enabled_tools=[]; verify those consumers before changing default semantics.

## Continuation and evidence compatibility

WorkflowHealthCheckerFactory currently chooses deferred JavaScript guidance solely from backend == codex. For the newly direct MCP gate, select the existing NativeFlowContinuationInstructionBuilder through the existing interface. Review this selector change explicitly: it changes transport guidance, while authored workflow/classification prompts, schemas and scoring remain unchanged. Do not keep instructions that ask the model to invoke a tool through a wrapper from which it has been excluded.

Native calls may carry name="flow_next" and namespace="mcp__solid_coder_flow_engine" rather than one flattened name. Preserve that optional field in the existing typed event model and use it in invocation matching. CodexProtocolReader currently recognizes flattened/wrapped flow calls only. Extend its existing logic and tests rather than weakening protocol assertions or writing another reader.

## Proposed transcript-support split

All components in this section belong under testSupport/harness/codex_protocol/, separate from production runtime. Their tests belong under tests/harness/codex_protocol/. Keep transcript data under the existing support fixtures/ directory. These helpers support both legacy and workflow observations; they do not change production flow completion or stop-hook behavior.

| Component | Existing/new and responsibility | Dependencies |
|---|---|---|
| CodexToolCallEvent | Existing typed model; retain optional native namespace and match direct, flattened and wrapped identities. | Existing JavaScriptArgumentsParser remains responsible for wrapped arguments. Namespace-aware matching must reject another server's identically named tool. |
| CodexToolResponseNormalizer | New extraction of existing recursive MCP-envelope/text-block normalization. | Inject typed JSON-decoding callables backed by the existing CodexMcpResult / CodexOutputText models and TypeAdapter. Return normalized text plus transport error status. |
| CodexToolFailureClassifier | New extraction of existing transport/response failure interpretation. | Inject JSON decoding at the boundary; preserve current error semantics, including script failures and error responses. Do not reinterpret classifier rejection as transport success. |
| CodexToolCompletionParser | Existing; retain correlation and construction of the existing completion model together. | Inject normalizer and failure-classifier callables. Expose a typed complete(call, output, tool) operation so the protocol reader reuses the same normalization. No separate completion-construction class. |
| CodexTranscriptEventCollector | New extraction of line decoding and typed event grouping. | Inject the existing typed event decoders. Keep format discrimination at this boundary; return grouped typed calls, outputs, prompts and usage. Evidence readers no longer switch on concrete event classes. |
| CodexTranscriptEvents | New data-only grouped projection; no behavior framework. | Lists of the existing call/output/prompt/token event types; preserve order and call IDs. |
| CodexProtocolReader | Existing; derives workflow/discovery/startup/retry/unanswered evidence. | Event-collection callable and shared completion parser operations, rather than its own MCP success decoder. Preserve failures for non-workflow tool calls too. |
| CodexTranscriptReaderFactory | New support-only construction owner. | Builds decoder adapters, normalizer, classifier, completion parser and collector; exposes make_completion_parser() and make_protocol_reader(). No defaults constructed inside business readers. |

```python
NormalizeResponse = Callable[[list[str]], tuple[list[str], bool]]
FailedCompletion = Callable[[CodexTranscriptToolCompletionEvent], bool]
CollectEvents = Callable[[Path], CodexTranscriptEvents]
DecodeJson[T] = Callable[[str], T]  # notation for an injected typed JSON decoder
TranscriptEvent = (CodexToolCallEvent | CodexToolOutputEvent
                   | CodexTranscriptPromptEvent | CodexTranscriptTimestampedTokenEvent)

CodexToolResponseNormalizer(
    decode_mcp: DecodeJson[CodexMcpResult],
    decode_blocks: DecodeJson[list[CodexOutputText]],
).normalize(blocks: list[str]) -> tuple[list[str], bool]
CodexToolFailureClassifier(
    decode_response: Callable[[str], tuple[object, int]],  # existing JSONDecoder.raw_decode
).failed(event: CodexTranscriptToolCompletionEvent) -> bool
CodexTranscriptEventCollector(
    decode_event: DecodeJson[TranscriptEvent],
).collect(transcript: Path) -> CodexTranscriptEvents
# Grouped value fields: calls, outputs, prompts, usage (typed lists, in source order).

CodexToolCompletionParser(normalize: NormalizeResponse, failed: FailedCompletion)
CodexToolCompletionParser.parse(
    line: str, calls: MutableMapping[str, CodexToolCallEvent], tool: str,
) -> CodexTranscriptToolCompletionEvent | None  # existing correlation API
CodexToolCompletionParser.complete(
    call: CodexToolCallEvent, output: CodexToolOutputEvent, tool: str,
) -> CodexTranscriptToolCompletionEvent | None
CodexToolCompletionParser.failed(event: CodexTranscriptToolCompletionEvent) -> bool

# Consumer dependencies are callable interfaces, not concrete helper types.
CodexProtocolReader(
    collect: CollectEvents,
    complete: Callable[[CodexToolCallEvent, CodexToolOutputEvent, str],
                       CodexTranscriptToolCompletionEvent | None],
    failed: FailedCompletion,
    normalize: NormalizeResponse,  # preserves failure evidence outside flow calls
)
CodexTranscriptReaderFactory.make_completion_parser() -> CodexToolCompletionParser
CodexTranscriptReaderFactory.make_protocol_reader() -> CodexProtocolReader
```

The two factory return types identify constructed objects; consumers inject their callable capabilities. A nominal interface is needed only if a consumer actually requires a multi-method contract that existing types cannot express clearly. Helpers with no collaborator do not get a ceremonial interface. Decoder adapters preserve ValidationError/invalid-input handling; grouped data and normalized completions use the existing typed models rather than new nested-dictionary readers.

Update all existing parser construction sites: CodexHealthReviewTranscriptReader, CodexReviewStageEvidenceReader, LiveGateProtocolVerification and the protocol tests. Update protocol-reader construction in live_gate_case_factory, codex_protocol/fixture.py and its tests. These are construction changes, not new legacy or flow-engine review suites. Do not alter terminal-tool policy or weaken post-completion assertions.

The existing health/stage readers and gate verifier receive parse/failed callables from their owning assembly points, instead of constructing parsers in business methods. The parse callable retains the existing (line, calls, tool) signature above. Audit/update live_gate_result_verification, legacy_health_comparison and solid_review_comparison support and their offline tests for these constructor changes. A reference inside the live-selection fixture is source-under-test, not an assembly point to rewrite automatically. Keep their unrelated review interpretation unchanged.

Direct output can be plain text blocks without a JSON MCP envelope. A correlated, non-error response must count as successful; another namespace's response, discovery output or an unanswered call must not. Both paths use the same normalizer and classifier, including historical flattened and exec-wrapped fixtures.

## Shared standalone-session integration

The gate uses the production launcher. Standalone workflow debugging and MCP integration clients use CodexLiveSessionRunner and LiveSessionRequest; the request already carries mcp_config and allowed_tools, but that runner currently ignores them.

- Add a support-only CodexLiveSessionCommandBuilder with an injected CodexConfigArgumentBuilding. Its build(request, result_path) operation owns shared-session command composition and calls the same adapter for explicit inline MCP configuration. Inject this operation into CodexLiveSessionRunner through Callable[[LiveSessionRequest, Path], list[str]].
- Add a trailing tool_output_token_limit field to LiveSessionRequest, defaulting to the existing canonical constant. Populate it from the selected model profile where available; pass the same value to global and per-tool overrides. Existing callers without an override retain the default. Do not infer a second policy from the parent shell environment.
- Wire construction in a support-only CodexLiveSessionRunnerFactory; update CodexTestBase and command-test support. The existing LiveGateExecution use of CodexLiveSessionRunner is artifact capture only: do not accidentally launch or install another session when updating that construction site.
- For sessions without inline MCP configuration, preserve installed-plugin discovery/configuration; do not add --ignore-user-config or empty MCP allowlists to that path. With explicit inline inputs, apply their selection using the shared adapter; do not claim these restrictions automatically cover additional plugin-supplied servers. Record that limitation in offline assertions.
- Audited request consumers: generic live_workflow_e2e_live_base, integration flow_e2e, flow_session_scoping and workflow_catalog_e2e support, plus shared/workflow-session-runner/environment_probe.py. The probe's placeholder mcp_config must be inspected before treating it as a real server configuration; do not silently parse it as production configuration.
- Known review risk: CodexLiveSessionRunner already owns setup/install, execution and artifact capture. This proposal extracts command composition only. A further lifecycle split is not approved implicitly: show its exact affected methods, dependencies and test migration before implementing it if the gate still requires that expansion.

```python
CodexLiveSessionCommandBuilder(config_arguments: CodexConfigArgumentBuilding).build(
    request: LiveSessionRequest, result_path: Path,
) -> list[str]
CodexLiveSessionRunner(
    ..., command: Callable[[LiveSessionRequest, Path], list[str]],
)  # existing lifecycle retained; construction supplied by its factory
CodexLiveSessionRunnerFactory.make() -> LiveSessionRunning  # existing protocol
LiveSessionRequest(..., tool_output_token_limit: int = DEFAULT_TOOL_OUTPUT_TOKEN_LIMIT)
```

## Anticipated review findings and implementation preflight

| Observed or anticipated finding | Planned response |
|---|---|
| Adapter SRP: selector parsing and name formatting in one renderer | Delegate to the independent selector and formatters above. |
| Formatter SRP: namespace and TOML-key behavior combined | Keep these separate; neither depends on the other. |
| OCP: direct regex calls in selection/formatting | Factories construct compiled operations; consumers receive typed callable interfaces. No new matcher registry or glob-contract misuse. |
| CS: module-level make_codex_runner construction function | Replace it with CodexRunnerFactory.make and update audited consumers; preserve the existing executor graph. |
| Parser SRP: correlation, normalization and failure interpretation | Extract normalization and classification; retain construction of the correlated completion with correlation. |
| Reader LSP: concrete event dispatch in evidence derivation | Move decoding/grouping to its boundary collaborator; the reader consumes typed grouped data. No new dictionary traversal. |
| Frontmatter findings on existing/new support classes | Use repository-required Python frontmatter syntax and capability descriptions. These metadata edits do not modify model prompts. |
| Existing shared-session lifecycle cohesion | Explicit decision checkpoint above; do not start another unplanned refactor or disable review. |

Review all prospective touched classes, constructor dependencies, consumers and frontmatter together before the first implementation patch. These decisions anticipate known findings; they do not guarantee automatic review will accept every patch. If review raises a new architectural requirement, report it and update the design before expanding scope.

## Acceptance and boundaries

- Every managed gate child receives its existing explicit MCP selection, direct namespace routing and configured per-tool/global budget through the production launcher.
- Raw hyphenated server IDs and normalized namespaces resolve to the same intended registered server; unrelated tools are not exposed.
- Controlled offline client checks prove actual exposed tools and complete retained output, not merely accepted CLI keys.
- Claude retains its existing allowed-tools/environment path; do not reinterpret Anthropic character metadata as Codex token policy.
- The existing shared harness remains the executor. Default gate tests exercise production launcher changes. Standalone shared-session launches with explicit MCP/tool inputs must reuse this translator where applicable, preserving plugin registration for sessions without inline MCP configuration; inventory those consumers before editing that path.
- No prompt wording, classifier, schema, score, fixture source or expectation changes to make failures pass. Existing legacy post-submission checks, fixture-2 SRP-3 denial, missing ISP coverage and SPEC-076 fixture parity remain separate.
- No unrelated runner/SRP refactor or review exclusion. If write review blocks the bounded patch on pre-existing structure, show the finding and seek a scoped decision; do not disable review implicitly.
- Group 3a is validated offline; stop before groups 3b/3c. Transcript compatibility, standalone wiring and controlled transport checks remain outstanding, so the overall spec is not complete. Live reruns require separate explicit authorization.

## References

- [Parent SPEC-050](../../Spec.md).
- [Exact outer-wrapper truncation report #33402](https://github.com/openai/codex/issues/33402).
- [Catalog precedence and independent wrapper budget #42367](https://github.com/openai/codex/issues/42367).
- [Reported direct-namespace workaround #32640](https://github.com/openai/codex/issues/32640).
- [Codex 0.164.0 namespace exposure implementation](https://github.com/openai/codex/blob/rust-v0.164.0/codex-rs/core/src/tools/spec_plan.rs).
- [Official MCP configuration](https://learn.chatgpt.com/docs/extend/mcp).

